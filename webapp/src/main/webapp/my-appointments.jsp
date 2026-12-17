<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My appointments | MediBook</title>
  <t:headFonts /><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/styles.css">
</head>
<body>
  <t:navbar activeNav="bookings" />
  <main class="page-shell bookings-shell">
    <header class="bookings-heading"><p class="page-eyebrow">Your care, in one place</p><h1 class="page-title">My appointments</h1><p class="page-subtitle">Review or cancel your confirmed appointments.</p></header>
    <c:if test="${param.cancelled eq '1'}"><p class="alert-success" role="status">Appointment cancelled successfully.</p></c:if>
    <c:choose>
      <c:when test="${empty appointments}"><section class="empty-card bookings-empty"><div class="booking-empty-mark" aria-hidden="true">＋</div><h2>No appointments yet</h2><p class="page-subtitle">Your appointments will appear here after booking.</p><a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Find a doctor</a></section></c:when>
      <c:otherwise><section class="booking-list" aria-label="Your appointments">
        <c:forEach var="item" items="${appointments}"><article class="booking-list-card"><div class="booking-list-head"><div><p class="booking-list-id">Appointment #<c:out value="${item.appointmentId}" /></p><h2><c:out value="${item.doctorName}" /></h2></div>
          <c:choose><c:when test="${item.status eq 'CONFIRMED'}"><span class="badge badge-green">CONFIRMED</span></c:when><c:when test="${item.status eq 'CANCELLED'}"><span class="badge badge-red">CANCELLED</span></c:when><c:otherwise><span class="badge badge-slate"><c:out value="${item.status}" /></span></c:otherwise></c:choose></div>
          <dl class="booking-list-details"><div><dt>Date</dt><dd><c:out value="${item.date}" /></dd></div><div><dt>Time</dt><dd><c:out value="${item.time}" /></dd></div></dl>
          <div class="booking-list-reason"><span>Reason for visit</span><p><c:out value="${item.reason}" /></p></div>
          <c:if test="${item.status eq 'CONFIRMED'}"><form method="post" action="${pageContext.request.contextPath}/my-appointments"><input type="hidden" name="appointment_id" value="${item.appointmentId}"><button class="btn btn-ghost btn-sm" type="submit">Cancel appointment</button></form></c:if>
        </article></c:forEach>
      </section></c:otherwise>
    </c:choose>
  </main>
</body></html>
