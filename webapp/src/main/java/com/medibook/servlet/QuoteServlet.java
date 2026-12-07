package com.medibook.servlet;

import com.medibook.config.Config;
import com.medibook.model.Doctor;
import com.medibook.model.Quote;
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
import java.util.HashMap;
import java.util.Map;

/**
 * Loads doctor, slot, and Billing Service price quote (POST /api/billing/quote),
 * then forwards to book.jsp for confirmation before booking.
 */
@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patient_id");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        String backToDoctors = req.getContextPath() + "/doctors";

        int doctorId = parsePositiveInt(req.getParameter("doctor_id"));
        int slotId = parsePositiveInt(req.getParameter("slot_id"));
        if (doctorId <= 0 || slotId <= 0) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "Valid doctor_id and slot_id parameters are required.",
                    backToDoctors,
                    "Back to Doctors"
            );
            return;
        }

        String backToSlots = req.getContextPath() + "/slots?doctor_id=" + doctorId;
        String doctorUrl = Config.getDoctorServiceUrl() + "/api/doctors/" + doctorId;
        String slotUrl = Config.getDoctorServiceUrl() + "/api/slots/" + slotId;
        String quoteUrl = Config.getBillingServiceUrl() + "/api/billing/quote";

        try {
            // 1. Fetch doctor details
            ApiClient.ApiResponse doctorResp = ApiClient.get(doctorUrl);
            if (!doctorResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, doctorResp, backToDoctors, "Back to Doctors");
                return;
            }
            Doctor doctor = ApiClient.gson().fromJson(doctorResp.getBody(), Doctor.class);

            // 2. Fetch slot details and verify it belongs to the doctor and is still available
            ApiClient.ApiResponse slotResp = ApiClient.get(slotUrl);
            if (!slotResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, slotResp, backToSlots, "Back to Slots");
                return;
            }
            Slot slot = ApiClient.gson().fromJson(slotResp.getBody(), Slot.class);

            if (slot.getDoctorId() != doctorId) {
                ServletHelper.forwardError(
                        req,
                        resp,
                        HttpServletResponse.SC_BAD_REQUEST,
                        "VALIDATION_ERROR",
                        "Selected slot does not belong to this doctor.",
                        backToSlots,
                        "Back to Slots"
                );
                return;
            }

            if (!"AVAILABLE".equalsIgnoreCase(slot.getStatus())) {
                ServletHelper.forwardError(
                        req,
                        resp,
                        HttpServletResponse.SC_CONFLICT,
                        "SLOT_NOT_AVAILABLE",
                        "Slot " + slotId + " is already booked.",
                        backToSlots,
                        "Choose Another Slot"
                );
                return;
            }

            // 3. Call Billing Service POST /api/billing/quote
            Map<String, Object> quotePayload = new HashMap<>();
            quotePayload.put("patient_id", patientId);
            quotePayload.put("doctor_id", doctorId);

            ApiClient.ApiResponse quoteResp = ApiClient.post(quoteUrl, quotePayload);
            if (!quoteResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, quoteResp, backToSlots, "Back to Slots");
                return;
            }
            Quote quote = ApiClient.gson().fromJson(quoteResp.getBody(), Quote.class);

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("doctor", doctor);
            req.setAttribute("slot", slot);
            req.setAttribute("quote", quote);

            req.getRequestDispatcher("/book.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backToSlots, "Back to Slots");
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
