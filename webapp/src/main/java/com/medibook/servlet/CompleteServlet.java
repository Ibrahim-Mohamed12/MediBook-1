package com.medibook.servlet;

import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import com.medibook.util.ServletHelper;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;

/**
 * Marks a CONFIRMED appointment as COMPLETED via Appointment Service
 * PUT /api/appointments/{id}/complete (called from doctor.jsp).
 */
@WebServlet("/complete")
public class CompleteServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/doctor-dashboard");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        int appointmentId = parsePositiveInt(req.getParameter("appointment_id"));
        String doctorId = req.getParameter("doctor_id") == null ? "" : req.getParameter("doctor_id").trim();
        String date = req.getParameter("date") == null ? "" : req.getParameter("date").trim();

        StringBuilder redirect = new StringBuilder(req.getContextPath()).append("/doctor-dashboard");
        if (!doctorId.isEmpty() && !date.isEmpty()) {
            redirect.append("?doctor_id=").append(URLEncoder.encode(doctorId, StandardCharsets.UTF_8))
                    .append("&date=").append(URLEncoder.encode(date, StandardCharsets.UTF_8));
        }
        String backUrl = redirect.toString();

        if (appointmentId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "A valid appointment_id is required to mark completed.",
                    backUrl,
                    "Back to Doctor Dashboard"
            );
            return;
        }

        String url = Config.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/complete";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.put(url, null);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, "Back to Doctor Dashboard");
                return;
            }
            String sep = backUrl.contains("?") ? "&" : "?";
            resp.sendRedirect(backUrl + sep + "completed=" + appointmentId);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to Doctor Dashboard");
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
