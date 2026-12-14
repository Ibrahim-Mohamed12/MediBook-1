package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.config.Config;
import com.medibook.model.AppointmentItem;
import com.medibook.model.Doctor;
import com.medibook.model.PatientAppointments;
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
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Fetches the logged-in patient's profile and appointments via Patient Service
 * GET /api/patients/{patient_id}/appointments and forwards to my-appointments.jsp.
 */
@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    private static final Type DOCTOR_LIST_TYPE = new TypeToken<List<Doctor>>() {}.getType();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patient_id");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        String url = Config.getPatientServiceUrl() + "/api/patients/" + patientId + "/appointments";
        String backUrl = req.getContextPath() + "/doctors";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.get(url);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, "Back to Doctors");
                return;
            }

            PatientAppointments patient = ApiClient.gson().fromJson(
                    apiResp.getBody(),
                    PatientAppointments.class
            );
            List<AppointmentItem> appointments = patient.getAppointments();

            enrichWithDoctorAndSlotDetails(appointments);

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("patient", patient);
            req.setAttribute("appointments", appointments);

            req.getRequestDispatcher("/my-appointments.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to Doctors");
        }
    }

    /**
     * Best-effort enrichment of doctor name/room and slot date/time from Doctor & Schedule Service.
     * Falls back to IDs if Doctor & Schedule Service is currently unavailable.
     */
    private void enrichWithDoctorAndSlotDetails(List<AppointmentItem> appointments) {
        if (appointments.isEmpty()) {
            return;
        }

        Map<Integer, Doctor> doctorsById = new HashMap<>();
        try {
            ApiClient.ApiResponse doctorsResp = ApiClient.get(Config.getDoctorServiceUrl() + "/api/doctors");
            if (doctorsResp.isSuccess()) {
                List<Doctor> doctors = ApiClient.gson().fromJson(doctorsResp.getBody(), DOCTOR_LIST_TYPE);
                if (doctors != null) {
                    for (Doctor d : doctors) {
                        doctorsById.put(d.getDoctorId(), d);
                    }
                }
            }
        } catch (ApiClient.ServiceUnavailableException ignored) {
            // Keep appointments visible even if Doctor & Schedule Service is down
            return;
        }

        Map<Integer, Slot> slotsById = new HashMap<>();
        for (AppointmentItem appt : appointments) {
            Doctor doc = doctorsById.get(appt.getDoctorId());
            if (doc != null) {
                appt.setDoctorName(doc.getName());
                appt.setDoctorSpecialty(doc.getSpecialty());
                appt.setDoctorRoom(doc.getRoom());
            }

            int slotId = appt.getSlotId();
            if (!slotsById.containsKey(slotId)) {
                try {
                    ApiClient.ApiResponse slotResp = ApiClient.get(
                            Config.getDoctorServiceUrl() + "/api/slots/" + slotId
                    );
                    if (slotResp.isSuccess()) {
                        slotsById.put(slotId, ApiClient.gson().fromJson(slotResp.getBody(), Slot.class));
                    } else {
                        slotsById.put(slotId, null);
                    }
                } catch (ApiClient.ServiceUnavailableException ignored) {
                    break;
                }
            }

            Slot slot = slotsById.get(slotId);
            if (slot != null) {
                appt.setSlotDate(slot.getSlotDate());
                appt.setStartTime(slot.getStartTime());
            }
        }
    }
}
