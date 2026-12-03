<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:url var="cssUrl" value="/assets/styles.css" />
<c:url var="doctorsUrl" value="/doctors" />
<c:url var="loginUrl" value="/login.jsp" />

<c:set var="resolvedCode" value="${not empty requestScope.errorCode ? requestScope.errorCode : 'SERVICE_ERROR'}" />
<c:set var="resolvedMessage" value="${not empty requestScope.errorMessage ? requestScope.errorMessage : 'This service is temporarily unavailable, please try again'}" />

<c:choose>
  <c:when test="${not empty requestScope.errorBackPath}">
    <c:set var="resolvedBackPath" value="${requestScope.errorBackPath}" />
    <c:set var="resolvedBackLabel" value="${not empty requestScope.errorBackLabel ? requestScope.errorBackLabel : 'Go back'}" />
  </c:when>
  <c:when test="${not empty sessionScope.patient_id}">
    <c:set var="resolvedBackPath" value="${doctorsUrl}" />
    <c:set var="resolvedBackLabel" value="Back to doctors" />
  </c:when>
  <c:otherwise>
    <c:set var="resolvedBackPath" value="${loginUrl}" />
    <c:set var="resolvedBackLabel" value="Back to sign in" />
  </c:otherwise>
</c:choose>

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Service Notice | <c:out value="${clinicLabel}" /></title>
  <t:headFonts />
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <t:navbar />

  <main class="error-shell">
    <section class="error-card" role="alert">
      <div class="error-icon" aria-hidden="true">!</div>
      <div>
        <span class="badge badge-red tabular">
          <c:if test="${not empty requestScope.errorStatus}">
            HTTP <c:out value="${requestScope.errorStatus}" /> &middot;
          </c:if>
          <c:out value="${resolvedCode}" />
        </span>
      </div>
      <h1 class="error-title">Unable to complete request</h1>
      <p class="error-message"><c:out value="${resolvedMessage}" /></p>

      <div class="error-actions">
        <a class="btn btn-primary" href="<c:out value='${resolvedBackPath}' />">
          <c:out value="${resolvedBackLabel}" />
        </a>
        <c:choose>
          <c:when test="${not empty sessionScope.patient_id}">
            <a class="btn btn-secondary" href="<c:out value='${doctorsUrl}' />">Clinic Doctors</a>
          </c:when>
          <c:otherwise>
            <a class="btn btn-secondary" href="<c:out value='${loginUrl}' />">Sign in</a>
          </c:otherwise>
        </c:choose>
      </div>
    </section>
  </main>
</body>
</html>
