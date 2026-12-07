<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:if test="${requestScope.doctor == null}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Available Slots - <c:out value="${doctor.name}" /> - <c:out value="${empty clinicName ? 'MediBook-1' : clinicName}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<jsp:include page="/WEB-INF/fragments/header.jsp" />

<main class="container">
    <div class="card doctor-banner">
        <div>
            <span class="badge"><c:out value="${doctor.specialty}" /></span>
            <h1 style="margin-top: 0.45rem;"><c:out value="${doctor.name}" /></h1>
            <p class="subtitle" style="margin-bottom: 0;">
                Room <strong><c:out value="${doctor.room}" /></strong>
                &middot; Consultation Fee: <span class="fee"><c:out value="${doctor.formattedFee}" /></span>
            </p>
        </div>
        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">&larr; Back to Doctors</a>
    </div>

    <form class="filter-bar" method="get" action="${pageContext.request.contextPath}/slots">
        <input type="hidden" name="doctor_id" value="${doctor.doctorId}">
        <div class="form-group">
            <label for="date">Filter by Date (optional)</label>
            <input type="date" id="date" name="date" value="<c:out value='${selectedDate}' />">
        </div>
        <button type="submit" class="btn btn-primary">Filter Date</button>
        <c:if test="${not empty selectedDate}">
            <a class="btn btn-secondary"
               href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}">Show All Dates</a>
        </c:if>
    </form>

    <c:choose>
        <c:when test="${empty slotsByDate}">
            <div class="empty-state">
                No available slots found for <c:out value="${doctor.name}" />
                <c:if test="${not empty selectedDate}">
                    on <strong><c:out value="${selectedDate}" /></strong>
                </c:if>.
            </div>
        </c:when>
        <c:otherwise>
            <p class="subtitle">
                Showing <strong><c:out value="${totalSlots}" /></strong> available slot(s) grouped by date. Select a time slot to review the price and book.
            </p>
            <c:forEach var="entry" items="${slotsByDate}">
                <section class="date-group">
                    <h2 class="date-heading"><c:out value="${entry.key}" /></h2>
                    <div class="slot-list">
                        <c:forEach var="slot" items="${entry.value}">
                            <a class="slot-pill"
                               href="${pageContext.request.contextPath}/quote?doctor_id=${doctor.doctorId}&amp;slot_id=${slot.slotId}">
                                <span><c:out value="${slot.startTime}" /></span>
                                <span class="slot-status">Book &rarr;</span>
                            </a>
                        </c:forEach>
                    </div>
                </section>
            </c:forEach>
        </c:otherwise>
    </c:choose>
</main>
</body>
</html>
