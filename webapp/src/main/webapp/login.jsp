<%@ page contentType="text/html;charset=UTF-8" language="java" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="t" tagdir="/WEB-INF/tags" %>

<c:set var="clinicLabel" value="${not empty applicationScope.clinicName ? applicationScope.clinicName : 'MediBook'}" />
<c:url var="cssUrl" value="/assets/styles.css" />
<c:url var="loginActionUrl" value="/login" />
<c:url var="registerPageUrl" value="/register.jsp" />

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Sign In | <c:out value="${clinicLabel}" /></title>
  <link rel="stylesheet" href="<c:out value='${cssUrl}' />">
</head>
<body>
  <div class="auth-page">
    <t:authAside
      headline="Private clinic booking, clear from the first click."
      subtitle="Sign in to browse specialists, inspect open time slots by date, and manage your visits across our clinic."
      footerNote="Patient Gateway · Service-Oriented Clinic Portal">
      <li>
        <span class="step-badge">1</span>
        <div>
          <strong>Browse specialists</strong>
          <span>Filter doctors by department and compare consultation fees in EGP.</span>
        </div>
      </li>
      <li>
        <span class="step-badge">2</span>
        <div>
          <strong>Inspect live availability</strong>
          <span>See open appointment slots grouped cleanly by clinic date.</span>
        </div>
      </li>
      <li>
        <span class="step-badge">3</span>
        <div>
          <strong>Transparent insurance &amp; loyalty</strong>
          <span>Supports BASIC, GOLD, and STAFF plans alongside repeat-visit discounts.</span>
        </div>
      </li>
    </t:authAside>

    <main class="auth-main">
      <div class="auth-card">
        <h2 class="auth-card-title">Welcome back</h2>
        <p class="auth-card-subtitle">Sign in with your registered patient email and password.</p>

        <c:if test="${param.registered eq '1'}">
          <div class="alert alert-success" role="status">
            Account created successfully. Please sign in to continue.
          </div>
        </c:if>

        <form class="form-stack" method="post" action="<c:out value='${loginActionUrl}' />">
          <div class="form-field">
            <label for="login-email">Email address</label>
            <input class="input" id="login-email" name="email" type="email" required autocomplete="email" placeholder="sara@example.com">
          </div>

          <div class="form-field">
            <label for="login-password">Password</label>
            <input class="input" id="login-password" name="password" type="password" required autocomplete="current-password" placeholder="Enter your password">
          </div>

          <button class="btn btn-primary btn-block" type="submit">Sign in</button>
        </form>

        <p class="auth-switch">
          New patient? <a href="<c:out value='${registerPageUrl}' />">Create a patient account</a>
        </p>
      </div>
    </main>
  </div>
</body>
</html>
