package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.config.Config;
import com.medibook.model.AppointmentItem;
import com.medibook.model.Doctor;
import com.medibook.model.Slot;
import com.medibook.util.ApiClient;
import com.medibook.util.ServletHelper;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.lang.reflect.Type;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * F2 (Bonus): Reschedules a CONFIRMED appointment to another available slot with the same doctor
 * via Appointment Service PUT /api/appointments/{id}/reschedule.
 */
@WebServlet("/reschedule")
public class RescheduleServlet extends HttpServlet {

    private static final Type SLOT_LIST_TYPE = new TypeToken<List<Slot>>() {}.getType();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patient_id");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        String backUrl = req.getContextPath() + "/my-appointments";
        int appointmentId = parsePositiveInt(req.getParameter("appointment_id"));
        if (appointmentId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "A valid appointment_id is required to reschedule.",
                    backUrl,
                    "Back to My Appointments"
            );
            return;
        }

        try {
            // 1. Load appointment
            String apptUrl = Config.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId;
            ApiClient.ApiResponse apptResp = ApiClient.get(apptUrl);
            if (!apptResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apptResp, backUrl, "Back to My Appointments");
                return;
            }
            AppointmentItem appointment = ApiClient.gson().fromJson(apptResp.getBody(), AppointmentItem.class);

            if (appointment.getPatientId() != patientId) {
                ServletHelper.forwardError(
                        req,
                        resp,
                        HttpServletResponse.SC_FORBIDDEN,
                        "FORBIDDEN",
                        "You can only reschedule your own appointments.",
                        backUrl,
                        "Back to My Appointments"
                );
                return;
            }

            if (!"CONFIRMED".equalsIgnoreCase(appointment.getStatus())) {
                ServletHelper.forwardError(
                        req,
                        resp,
                        HttpServletResponse.SC_CONFLICT,
                        "INVALID_STATUS",
                        "Only CONFIRMED appointments can be rescheduled.",
                        backUrl,
                        "Back to My Appointments"
                );
                return;
            }

            // 2. Load doctor, current slot, and available slots for the same doctor
            String doctorUrl = Config.getDoctorServiceUrl() + "/api/doctors/" + appointment.getDoctorId();
            ApiClient.ApiResponse doctorResp = ApiClient.get(doctorUrl);
            if (!doctorResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, doctorResp, backUrl, "Back to My Appointments");
                return;
            }
            Doctor doctor = ApiClient.gson().fromJson(doctorResp.getBody(), Doctor.class);

            String currentSlotUrl = Config.getDoctorServiceUrl() + "/api/slots/" + appointment.getSlotId();
            ApiClient.ApiResponse currentSlotResp = ApiClient.get(currentSlotUrl);
            Slot currentSlot = currentSlotResp.isSuccess()
                    ? ApiClient.gson().fromJson(currentSlotResp.getBody(), Slot.class)
                    : null;

            String availSlotsUrl = doctorUrl + "/slots";
            ApiClient.ApiResponse slotsResp = ApiClient.get(availSlotsUrl);
            if (!slotsResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, slotsResp, backUrl, "Back to My Appointments");
                return;
            }
            List<Slot> slots = ApiClient.gson().fromJson(slotsResp.getBody(), SLOT_LIST_TYPE);

            Map<String, List<Slot>> slotsByDate = new LinkedHashMap<>();
            for (Slot slot : slots) {
                slotsByDate.computeIfAbsent(slot.getSlotDate(), k -> new ArrayList<>()).add(slot);
            }

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("appointment", appointment);
            req.setAttribute("doctor", doctor);
            req.setAttribute("currentSlot", currentSlot);
            req.setAttribute("slotsByDate", slotsByDate);
            req.setAttribute("totalSlots", slots.size());

            req.getRequestDispatcher("/reschedule.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to My Appointments");
        }
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String backUrl = req.getContextPath() + "/my-appointments";
        int appointmentId = parsePositiveInt(req.getParameter("appointment_id"));
        int newSlotId = parsePositiveInt(req.getParameter("new_slot_id"));

        if (appointmentId <= 0 || newSlotId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "Valid appointment_id and new_slot_id are required to reschedule.",
                    backUrl,
                    "Back to My Appointments"
            );
            return;
        }

        Map<String, Object> payload = new HashMap<>();
        payload.put("new_slot_id", newSlotId);

        String url = Config.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/reschedule";
        String retryUrl = req.getContextPath() + "/reschedule?appointment_id=" + appointmentId;

        try {
            ApiClient.ApiResponse apiResp = ApiClient.put(url, payload);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, retryUrl, "Back to Reschedule");
                return;
            }
            resp.sendRedirect(backUrl + "?rescheduled=" + appointmentId);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to My Appointments");
        }
    }

    private int parsePositiveInt(String value) {
        if (value == null || value.isBlank()) {
            return -1;
        }
        try {
            int parsed = Integer.parseInt(value.trim());
            return parsed > 0 ? parsed : -1;
        } catch (NumberFormatException e) {
            return -1;
        }
    }
}
