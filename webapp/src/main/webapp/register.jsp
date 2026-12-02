<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="auth-container">
    <div class="card">
        <h1>Create Patient Account</h1>
        <p class="subtitle">Register to browse doctors and view available appointment slots.</p>

        <form method="post" action="${pageContext.request.contextPath}/register">
            <div class="form-group">
                <label for="name">Full Name</label>
                <input type="text" id="name" name="name" required placeholder="e.g. Sara Ahmed">
            </div>

            <div class="form-group">
                <label for="email">Email Address</label>
                <input type="email" id="email" name="email" required placeholder="sara@example.com">
            </div>

            <div class="form-group">
                <label for="phone">Phone Number</label>
                <input type="text" id="phone" name="phone" required placeholder="01012345678"
                       pattern="01[0-9]{9}" title="11 digits starting with 01">
                <div class="hint">11 digits starting with 01 (e.g. 01098765432).</div>
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required minlength="6"
                       placeholder="At least 6 characters">
            </div>

            <div class="form-group">
                <label for="insurance_plan_code">Insurance Plan</label>
                <select id="insurance_plan_code" name="insurance_plan_code">
                    <option value="none">None (No Insurance)</option>
                    <option value="BASIC">BASIC - Basic Health</option>
                    <option value="GOLD">GOLD - Gold Care</option>
                    <option value="STAFF">STAFF - University Staff</option>
                </select>
            </div>

            <button type="submit" class="btn btn-primary btn-block">Register</button>
        </form>

        <div class="auth-footer">
            Already have an account?
            <a href="${pageContext.request.contextPath}/login.jsp">Sign in</a>
        </div>
    </div>
</main>
</body>
</html>
