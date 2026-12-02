<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.doctors == null}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doctors - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <h1>Clinic Doctors</h1>
    <p class="subtitle">Filter by specialty and choose a doctor to view their available time slots.</p>

    <form class="filter-bar" method="get" action="${pageContext.request.contextPath}/doctors">
        <div class="form-group">
            <label for="specialty">Filter by Specialty</label>
            <select id="specialty" name="specialty">
                <option value="">All Specialties</option>
                <c:forEach var="spec" items="${specialties}">
                    <option value="${spec}" <c:if test="${spec == selectedSpecialty}">selected</c:if>>
                        <c:out value="${spec}" />
                    </option>
                </c:forEach>
            </select>
        </div>
        <button type="submit" class="btn btn-primary">Filter</button>
        <c:if test="${not empty selectedSpecialty}">
            <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">Clear</a>
        </c:if>
    </form>

    <c:choose>
        <c:when test="${empty doctors}">
            <div class="empty-state">
                No doctors found
                <c:if test="${not empty selectedSpecialty}">
                    for specialty <strong><c:out value="${selectedSpecialty}" /></strong>
                </c:if>.
            </div>
        </c:when>
        <c:otherwise>
            <div class="doctor-grid">
                <c:forEach var="doc" items="${doctors}">
                    <div class="doctor-card">
                        <div>
                            <span class="badge"><c:out value="${doc.specialty}" /></span>
                            <h2 style="margin-top: 0.6rem;"><c:out value="${doc.name}" /></h2>
                            <ul class="doctor-meta">
                                <li>Room: <strong><c:out value="${doc.room}" /></strong></li>
                                <li>Consultation fee: <span class="fee"><c:out value="${doc.formattedFee}" /></span></li>
                            </ul>
                        </div>
                        <a class="btn btn-primary btn-block"
                           href="${pageContext.request.contextPath}/slots?doctor_id=${doc.doctorId}">
                            View Available Slots
                        </a>
                    </div>
                </c:forEach>
            </div>
        </c:otherwise>
    </c:choose>
</main>
</body>
</html>
