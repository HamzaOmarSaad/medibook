<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>
<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Doctor dashboard | MediBook</title>
<t:headFonts /><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/styles.css">
</head><body><t:navbar activeNav="doctor" />
<main class="page-shell bookings-shell"><header class="bookings-heading"><p class="page-eyebrow">Clinic schedule</p><h1 class="page-title">Doctor dashboard</h1><p class="page-subtitle">Review visits and mark completed appointments.</p></header>
<form class="date-filter-form" method="get" action="${pageContext.request.contextPath}/doctor-dashboard"><label>Doctor ID <input type="number" name="doctor_id" min="1" value="${doctorId}" required></label><label>Date <input type="date" name="date" value="${visitDate}" required></label><button class="btn btn-primary" type="submit">View appointments</button></form>
<c:if test="${param.completed eq '1'}"><p role="status">Appointment marked completed.</p></c:if>
<c:choose><c:when test="${empty visits}"><section class="empty-card bookings-empty"><h2>No appointments for this date</h2><p class="page-subtitle">Choose another date or doctor.</p></section></c:when><c:otherwise>
<section class="booking-list" aria-label="Appointments for selected date"><c:forEach var="visit" items="${visits}"><article class="booking-list-card"><div class="booking-list-head"><div><p class="booking-list-id">Appointment #<c:out value="${visit.appointmentId}" /></p><h2><c:out value="${visit.patientName}" /></h2></div><span class="badge badge-slate"><c:out value="${visit.status}" /></span></div><dl class="booking-list-details"><div><dt>Time</dt><dd><c:out value="${visit.time}" /></dd></div><div><dt>Reason</dt><dd><c:out value="${visit.reason}" /></dd></div></dl><c:if test="${visit.status eq 'CONFIRMED'}"><form method="post" action="${pageContext.request.contextPath}/doctor-dashboard"><input type="hidden" name="appointment_id" value="${visit.appointmentId}"><input type="hidden" name="doctor_id" value="${doctorId}"><input type="hidden" name="date" value="${visitDate}"><button class="btn btn-primary btn-sm" type="submit">Mark completed</button></form></c:if></article></c:forEach></section>
</c:otherwise></c:choose></main></body></html>
