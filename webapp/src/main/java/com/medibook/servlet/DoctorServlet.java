package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.config.Config;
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
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

/**
 * Fetches doctors (optionally filtered by specialty) from Doctor & Schedule Service
 * and forwards to index.jsp.
 */
@WebServlet(urlPatterns = {"/doctors", ""})
public class DoctorServlet extends HttpServlet {

    private static final Type DOCTOR_LIST_TYPE = new TypeToken<List<Doctor>>() {}.getType();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String specialty = req.getParameter("specialty");
        specialty = specialty == null ? "" : specialty.trim();

        String baseUrl = Config.getDoctorServiceUrl() + "/api/doctors";
        String backUrl = req.getContextPath() + "/doctors";

        try {
            // Fetch full doctor list to populate all available specialties in the filter dropdown
            ApiClient.ApiResponse allResp = ApiClient.get(baseUrl);
            if (!allResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, allResp, backUrl, "Try Again");
                return;
            }
            List<Doctor> allDoctors = ApiClient.gson().fromJson(allResp.getBody(), DOCTOR_LIST_TYPE);
            Set<String> specialties = new TreeSet<>();
            for (Doctor d : allDoctors) {
                if (d.getSpecialty() != null && !d.getSpecialty().isBlank()) {
                    specialties.add(d.getSpecialty());
                }
            }

            List<Doctor> doctors;
            if (!specialty.isEmpty()) {
                String filteredUrl = baseUrl + "?specialty="
                        + URLEncoder.encode(specialty, StandardCharsets.UTF_8);
                ApiClient.ApiResponse filteredResp = ApiClient.get(filteredUrl);
                if (!filteredResp.isSuccess()) {
                    ServletHelper.forwardApiError(req, resp, filteredResp, backUrl, "Back to Doctors");
                    return;
                }
                doctors = ApiClient.gson().fromJson(filteredResp.getBody(), DOCTOR_LIST_TYPE);
            } else {
                doctors = allDoctors;
            }

            ServletHelper.setCommonAttributes(req);
            req.setAttribute("doctors", doctors);
            req.setAttribute("specialties", specialties);
            req.setAttribute("selectedSpecialty", specialty);

            req.getRequestDispatcher("/index.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Try Again");
        }
    }
}
