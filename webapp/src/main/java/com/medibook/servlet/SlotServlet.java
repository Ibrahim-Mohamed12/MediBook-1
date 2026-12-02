package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.config.Config;
import com.medibook.model.Doctor;
import com.medibook.model.Slot;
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
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Fetches one doctor and their available slots (grouped by date) from
 * Doctor & Schedule Service and forwards to slots.jsp.
 */
@WebServlet("/slots")
public class SlotServlet extends HttpServlet {

    private static final Type SLOT_LIST_TYPE = new TypeToken<List<Slot>>() {}.getType();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String doctorIdParam = req.getParameter("doctor_id");
        String dateParam = req.getParameter("date");
        dateParam = dateParam == null ? "" : dateParam.trim();

        String backUrl = req.getContextPath() + "/doctors";

        int doctorId;
        try {
            doctorId = Integer.parseInt(doctorIdParam == null ? "" : doctorIdParam.trim());
            if (doctorId <= 0) {
                throw new NumberFormatException("Non-positive doctor_id");
            }
        } catch (NumberFormatException e) {
            ServletHelper.forwardError(
                    req,
                    resp,
                    HttpServletResponse.SC_BAD_REQUEST,
                    "VALIDATION_ERROR",
                    "A valid doctor_id is required.",
                    backUrl,
                    "Back to Doctors"
            );
            return;
        }

        String doctorUrl = Config.getDoctorServiceUrl() + "/api/doctors/" + doctorId;
        String slotsUrl = doctorUrl + "/slots";
        if (!dateParam.isEmpty()) {
            slotsUrl += "?date=" + URLEncoder.encode(dateParam, StandardCharsets.UTF_8);
        }

        try {
            ApiClient.ApiResponse doctorResp = ApiClient.get(doctorUrl);
            if (!doctorResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, doctorResp, backUrl, "Back to Doctors");
                return;
            }
            Doctor doctor = ApiClient.gson().fromJson(doctorResp.getBody(), Doctor.class);

            ApiClient.ApiResponse slotsResp = ApiClient.get(slotsUrl);
            if (!slotsResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, slotsResp, backUrl, "Back to Doctors");
                return;
            }
            List<Slot> slots = ApiClient.gson().fromJson(slotsResp.getBody(), SLOT_LIST_TYPE);

            Map<String, List<Slot>> slotsByDate = new LinkedHashMap<>();
            for (Slot slot : slots) {
                slotsByDate.computeIfAbsent(slot.getSlotDate(), k -> new ArrayList<>()).add(slot);
            }

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("doctor", doctor);
            req.setAttribute("slotsByDate", slotsByDate);
            req.setAttribute("totalSlots", slots.size());
            req.setAttribute("selectedDate", dateParam);

            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to Doctors");
        }
    }
}
