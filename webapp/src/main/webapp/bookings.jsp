<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>
<c:redirect url="/my-appointments" />
<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:url var="cssUrl" value="/assets/styles.css"><c:param name="v" value="bookings-cards-2" /></c:url>
<c:url var="doctorsUrl" value="/doctors" />
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My bookings | <c:out value="${clinicLabel}" /></title>
  <t:headFonts />
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <t:navbar activeNav="bookings" />
  <main class="page-shell bookings-shell">
    <header class="bookings-heading">
      <p class="page-eyebrow">Your care, in one place</p>
      <h1 class="page-title">My bookings</h1>
      <p class="page-subtitle">Review the appointments linked to your patient account.</p>
    </header>

    <c:choose>
      <c:when test="${empty requestScope.bookings}">
        <section class="empty-card bookings-empty">
          <div class="booking-empty-mark" aria-hidden="true">＋</div>
          <h2>No bookings yet</h2>
          <p class="page-subtitle">When you book a visit, its date, doctor, and status will appear here.</p>
          <a class="btn btn-primary" href="<c:out value='${doctorsUrl}' />">Find a doctor</a>
        </section>
      </c:when>
      <c:otherwise>
        <p class="bookings-count"><c:out value="${requestScope.bookingCount}" />
          <c:choose><c:when test="${requestScope.bookingCount == 1}">appointment</c:when><c:otherwise>appointments</c:otherwise></c:choose>
        </p>
        <section class="booking-list" aria-label="Your appointments">
          <c:forEach var="booking" items="${requestScope.bookings}">
            <article class="booking-list-card">
              <div class="booking-list-head">
                <div>
                  <p class="booking-list-id">Appointment #<c:out value="${booking.appointmentId}" /></p>
                  <h2><c:out value="${booking.doctorName}" /></h2>
                  <c:if test="${not empty booking.specialty}">
                    <p class="booking-list-specialty"><c:out value="${booking.specialty}" /></p>
                  </c:if>
                </div>
                <c:choose>
                  <c:when test="${booking.status eq 'CONFIRMED'}"><span class="badge badge-green"><c:out value="${booking.status}" /></span></c:when>
                  <c:when test="${booking.status eq 'CANCELLED'}"><span class="badge badge-red"><c:out value="${booking.status}" /></span></c:when>
                  <c:otherwise><span class="badge badge-slate"><c:out value="${booking.status}" /></span></c:otherwise>
                </c:choose>
              </div>
              <dl class="booking-list-details">
                <div><dt>Appointment date</dt><dd><c:out value="${booking.slotDate}" /></dd></div>
                <div><dt>Time</dt><dd><c:out value="${booking.startTime}" /></dd></div>
                <c:if test="${not empty booking.room}"><div><dt>Room</dt><dd><c:out value="${booking.room}" /></dd></div></c:if>
              </dl>
              <div class="booking-list-reason"><span>Reason for visit</span><p><c:out value="${booking.reason}" /></p></div>
              <c:if test="${not empty booking.bookedOn}"><p class="booking-list-created">Booked on <c:out value="${booking.bookedOn}" /></p></c:if>
            </article>
          </c:forEach>
        </section>
      </c:otherwise>
    </c:choose>
  </main>
</body>
</html>
