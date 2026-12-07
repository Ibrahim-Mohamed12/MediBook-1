package com.medibook.servlet;

import com.medibook.config.Config;
import com.medibook.model.BookingConfirmation;
import com.medibook.util.ApiClient;
import com.medibook.util.ServletHelper;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Submits a booking request to Appointment Service POST /api/appointments/book
 * and forwards the confirmation details to confirmation.jsp.
 */
@WebServlet("/book")
public class BookServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/doctors");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patient_id");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        int doctorId = parsePositiveInt(req.getParameter("doctor_id"));
        int slotId = parsePositiveInt(req.getParameter("slot_id"));
        String reason = req.getParameter("reason") == null ? "" : req.getParameter("reason").trim();

        String backUrl = doctorId > 0
                ? req.getContextPath() + "/slots?doctor_id=" + doctorId
                : req.getContextPath() + "/doctors";
        String backLabel = doctorId > 0 ? "Back to Slots" : "Back to Doctors";

        if (doctorId <= 0 || slotId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "Valid doctor_id and slot_id are required to book an appointment.",
                    backUrl,
                    backLabel
            );
            return;
        }

        if (reason.isEmpty()) {
            String quoteBackUrl = req.getContextPath() + "/quote?doctor_id=" + doctorId + "&slot_id=" + slotId;
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "Please enter a reason for your visit.",
                    quoteBackUrl,
                    "Back to Booking"
            );
            return;
        }

        Map<String, Object> payload = new HashMap<>();
        payload.put("patient_id", patientId);
        payload.put("doctor_id", doctorId);
        payload.put("slot_id", slotId);
        payload.put("reason", reason);

        String url = Config.getAppointmentServiceUrl() + "/api/appointments/book";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.post(url, payload);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, backLabel);
                return;
            }

            BookingConfirmation confirmation = ApiClient.gson().fromJson(
                    apiResp.getBody(),
                    BookingConfirmation.class
            );

            if (confirmation == null || confirmation.getAppointmentId() <= 0) {
                ServletHelper.forwardError(
                        req,
                        resp,
                        HttpServletResponse.SC_BAD_GATEWAY,
                        "INVALID_RESPONSE",
                        "Received an unexpected response from the Appointment Service.",
                        backUrl,
                        backLabel
                );
                return;
            }

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("confirmation", confirmation);
            req.setAttribute("reason", reason);

            req.getRequestDispatcher("/confirmation.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, backLabel);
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
