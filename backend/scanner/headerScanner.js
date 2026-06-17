const axios = require("axios");

const SECURITY_HEADERS = [
  "Content-Security-Policy",
  "Strict-Transport-Security",
  "X-Frame-Options",
  "X-Content-Type-Options",
  "Referrer-Policy",
  "Permissions-Policy"
];

const HEADER_WEIGHTS = {
  "Content-Security-Policy": 20,
  "Strict-Transport-Security": 15,
  "X-Frame-Options": 15,
  "X-Content-Type-Options": 15,
  "Referrer-Policy": 10,
  "Permissions-Policy": 10,
  HTTPS: 15
};

function normalizeHeaderName(headerName) {
  return headerName.toLowerCase();
}

function hasHeader(responseHeaders, headerName) {
  return Object.prototype.hasOwnProperty.call(
    responseHeaders,
    normalizeHeaderName(headerName)
  );
}

function calculateSecurityScore(headers, httpsEnabled) {
  let score = httpsEnabled ? HEADER_WEIGHTS.HTTPS : 0;

  for (const header of SECURITY_HEADERS) {
    if (headers[header]) {
      score += HEADER_WEIGHTS[header];
    }
  }

  return Math.max(0, Math.min(100, score));
}

function getRiskLevel(score) {
  if (score >= 90) return "EXCELLENT";
  if (score >= 75) return "LOW";
  if (score >= 50) return "MEDIUM";
  if (score >= 25) return "HIGH";
  return "CRITICAL";
}

function buildRecommendations(headers, httpsEnabled) {
  const recommendations = [];

  if (!httpsEnabled) {
    recommendations.push("Enable HTTPS and redirect all HTTP traffic to HTTPS.");
  }

  for (const header of SECURITY_HEADERS) {
    if (!headers[header]) {
      recommendations.push(`Add ${header} header.`);
    }
  }

  if (recommendations.length === 0) {
    recommendations.push("All required security headers are present. Review policy values periodically.");
  }

  return recommendations;
}

function toAbsoluteUrl(inputUrl) {
  const trimmed = inputUrl.trim();
  const withProtocol = /^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`;
  return new URL(withProtocol).toString();
}

async function scanTarget(inputUrl) {
  const target = toAbsoluteUrl(inputUrl);
  const startedAt = new Date();

  try {
    const response = await axios.get(target, {
      maxRedirects: 10,
      timeout: Number(process.env.SCAN_TIMEOUT_MS || 10000),
      validateStatus: () => true,
      headers: {
        "User-Agent": "SecurityHeaderScanner/1.0"
      }
    });

    const finalUrl =
      response.request?.res?.responseUrl ||
      response.request?._redirectable?._currentUrl ||
      target;
    const httpsEnabled = finalUrl.toLowerCase().startsWith("https://");

    const headers = {};
    for (const header of SECURITY_HEADERS) {
      headers[header] = hasHeader(response.headers, header);
    }

    const securityScore = calculateSecurityScore(headers, httpsEnabled);

    return {
      target,
      statusCode: response.status,
      httpsEnabled,
      redirected: finalUrl !== target,
      finalUrl,
      securityScore,
      riskLevel: getRiskLevel(securityScore),
      headers,
      recommendations: buildRecommendations(headers, httpsEnabled),
      scanTime: startedAt.toISOString()
    };
  } catch (error) {
    const scanError = new Error(`Unable to scan target: ${error.message}`);
    scanError.name = "ScanError";
    scanError.status = 502;
    throw scanError;
  }
}

module.exports = {
  SECURITY_HEADERS,
  scanTarget,
  calculateSecurityScore,
  getRiskLevel
};

