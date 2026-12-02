<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Error - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="auth-container">
    <div class="card">
        <h1>Something went wrong</h1>

        <div class="alert alert-error">
            <c:choose>
                <c:when test="${not empty errorMessage}">
                    <c:out value="${errorMessage}" />
                </c:when>
                <c:otherwise>
                    An unexpected error occurred. Please try again.
                </c:otherwise>
            </c:choose>
        </div>

        <c:choose>
            <c:when test="${not empty backUrl}">
                <a class="btn btn-primary" href="<c:out value='${backUrl}' />">
                    <c:out value="${empty backLabel ? 'Go Back' : backLabel}" />
                </a>
            </c:when>
            <c:when test="${not empty sessionScope.patient_id}">
                <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Back to Doctors</a>
            </c:when>
            <c:otherwise>
                <a class="btn btn-primary" href="${pageContext.request.contextPath}/login.jsp">Back to Login</a>
            </c:otherwise>
        </c:choose>
    </div>
</main>
</body>
</html>
