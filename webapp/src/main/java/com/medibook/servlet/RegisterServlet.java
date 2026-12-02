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
import java.util.HashMap;
import java.util.Map;

/**
 * Handles patient registration by calling Patient Service POST /api/patients/register.
 */
@WebServlet("/register")
public class RegisterServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        ServletHelper.setCommonAttributes(req);
        req.getRequestDispatcher("/register.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        String name = trimOrEmpty(req.getParameter("name"));
        String email = trimOrEmpty(req.getParameter("email"));
        String phone = trimOrEmpty(req.getParameter("phone"));
        String password = req.getParameter("password") == null ? "" : req.getParameter("password");
        String insurancePlan = trimOrEmpty(req.getParameter("insurance_plan_code"));

        Map<String, Object> payload = new HashMap<>();
        payload.put("name", name);
        payload.put("email", email);
        payload.put("phone", phone);
        payload.put("password", password);
        if (!insurancePlan.isEmpty() && !"none".equalsIgnoreCase(insurancePlan)) {
            payload.put("insurance_plan_code", insurancePlan);
        } else {
            payload.put("insurance_plan_code", null);
        }

        String url = Config.getPatientServiceUrl() + "/api/patients/register";
        String backUrl = req.getContextPath() + "/register.jsp";

        try {
            ApiClient.ApiResponse apiResp = ApiClient.post(url, payload);
            if (!apiResp.isSuccess()) {
                ServletHelper.forwardApiError(req, resp, apiResp, backUrl, "Back to Registration");
                return;
            }
            resp.sendRedirect(req.getContextPath() + "/login.jsp?registered=1");
        } catch (ApiClient.ServiceUnavailableException e) {
            ServletHelper.forwardServiceDown(req, resp, backUrl, "Back to Registration");
        }
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }
}
