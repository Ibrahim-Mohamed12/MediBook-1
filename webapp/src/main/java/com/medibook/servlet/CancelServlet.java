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

/**
 * Cancels a CONFIRMED appointment via Appointment Service PUT /api/appointments/{id}/cancel.
 */
@WebServlet("/cancel")
public class CancelServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/my-appointments");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String backUrl = req.getContextPath() + "/my-appointments";
        int appointmentId = parsePositiveInt(req.getParameter("appointment_id"));
        if (appointmentId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "A valid appointment_id is required to cancel.",
                    backUrl,
                    "Back to My Appointments"
            );
            return;
        }

        String url = Config.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/cancel";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.put(url, null);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, "Back to My Appointments");
                return;
            }
            resp.sendRedirect(backUrl + "?cancelled=" + appointmentId);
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
