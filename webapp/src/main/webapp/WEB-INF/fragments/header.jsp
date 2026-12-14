<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<header class="navbar">
    <a class="brand" href="${pageContext.request.contextPath}/doctors">
        <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" />
    </a>
    <nav class="nav-links">
        <c:choose>
            <c:when test="${not empty sessionScope.patient_id}">
                <a href="${pageContext.request.contextPath}/doctors">Doctors</a>
                <a href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
                <a href="${pageContext.request.contextPath}/doctor-dashboard">Doctor Dashboard</a>
                <span class="nav-user">
                    Signed in as <strong><c:out value="${sessionScope.patient_name}" /></strong>
                </span>
                <a class="btn btn-secondary" href="${pageContext.request.contextPath}/logout">Logout</a>
            </c:when>
            <c:otherwise>
                <a href="${pageContext.request.contextPath}/login.jsp">Login</a>
                <a class="btn btn-primary" href="${pageContext.request.contextPath}/register.jsp">Register</a>
            </c:otherwise>
        </c:choose>
    </nav>
</header>
