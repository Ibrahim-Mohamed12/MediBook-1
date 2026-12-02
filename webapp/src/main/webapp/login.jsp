<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="auth-container">
    <div class="card">
        <h1>Patient Login</h1>
        <p class="subtitle">Sign in to your <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /> account.</p>

        <c:if test="${param.registered == '1'}">
            <div class="alert alert-success">
                Registration successful! You can now sign in with your email and password.
            </div>
        </c:if>

        <form method="post" action="${pageContext.request.contextPath}/login">
            <div class="form-group">
                <label for="email">Email Address</label>
                <input type="email" id="email" name="email" required placeholder="sara@example.com">
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required placeholder="Enter your password">
            </div>

            <button type="submit" class="btn btn-primary btn-block">Sign In</button>
        </form>

        <div class="auth-footer">
            New to <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" />?
            <a href="${pageContext.request.contextPath}/register.jsp">Create an account</a>
        </div>
    </div>
</main>
</body>
</html>
