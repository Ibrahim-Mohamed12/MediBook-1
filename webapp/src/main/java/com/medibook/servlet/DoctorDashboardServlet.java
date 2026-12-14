package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.config.Config;
import com.medibook.model.AppointmentItem;
import com.medibook.model.Doctor;
import com.medibook.util.ApiClient;
import com.medibook.util.ServletHelper;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.lang.reflect.Type;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.List;

/**
 * F1 Doctor Dashboard: pick a doctor and a date, view that day's appointments
 * via Appointment Service GET /api/appointments?doctor_id=...&date=...,
 * and allow marking CONFIRMED appointments as COMPLETED.
 */
@WebServlet("/doctor-dashboard")
public class DoctorDashboardServlet extends HttpServlet {

    private static final Type DOCTOR_LIST_TYPE = new TypeToken<List<Doctor>>() {}.getType();
    private static final Type APPOINTMENT_LIST_TYPE = new TypeToken<List<AppointmentItem>>() {}.getType();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String backUrl = req.getContextPath() + "/doctor-dashboard";
        String doctorIdParam = req.getParameter("doctor_id");
        String dateParam = req.getParameter("date");
        dateParam = dateParam == null ? "" : dateParam.trim();

        try {
            // 1. Load all doctors for the dropdown
            ApiClient.ApiResponse doctorsResp = ApiClient.get(Config.getDoctorServiceUrl() + "/api/doctors");
            if (!doctorsResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, doctorsResp, req.getContextPath() + "/doctors", "Back to Doctors");
                return;
            }
            List<Doctor> doctors = ApiClient.gson().fromJson(doctorsResp.getBody(), DOCTOR_LIST_TYPE);

            int selectedDoctorId = parsePositiveInt(doctorIdParam);
            Doctor selectedDoctor = null;
            if (selectedDoctorId > 0) {
                for (Doctor d : doctors) {
                    if (d.getDoctorId() == selectedDoctorId) {
                        selectedDoctor = d;
                        break;
                    }
                }
            }

            List<AppointmentItem> appointments = Collections.emptyList();
            boolean searched = false;

            // 2. If both doctor and date are chosen, query Appointment Service
            if (selectedDoctorId > 0 && !dateParam.isEmpty()) {
                searched = true;
                String apptUrl = Config.getAppointmentServiceUrl()
                        + "/api/appointments?doctor_id=" + selectedDoctorId
                        + "&date=" + URLEncoder.encode(dateParam, StandardCharsets.UTF_8);

                ApiClient.ApiResponse apptResp = ApiClient.get(apptUrl);
                if (!apptResp.isSuccess()) {
                    ServletHelper.forwardApiError(req, resp, apptResp, backUrl, "Back to Doctor Dashboard");
                    return;
                }
                appointments = ApiClient.gson().fromJson(apptResp.getBody(), APPOINTMENT_LIST_TYPE);
            }

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("doctors", doctors);
            req.setAttribute("selectedDoctorId", selectedDoctorId > 0 ? selectedDoctorId : null);
            req.setAttribute("selectedDoctor", selectedDoctor);
            req.setAttribute("selectedDate", dateParam);
            req.setAttribute("appointments", appointments);
            req.setAttribute("searched", searched);

            req.getRequestDispatcher("/doctor.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Try Again");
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
