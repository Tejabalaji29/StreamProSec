function validateScanRequest(body) {
  if (!body || typeof body !== "object") {
    const error = new Error("Request body must be a JSON object.");
    error.status = 400;
    throw error;
  }

  const { url } = body;

  if (!url || typeof url !== "string") {
    const error = new Error('Field "url" is required and must be a string.');
    error.status = 400;
    throw error;
  }

  const trimmed = url.trim();
  if (trimmed.length > 2048) {
    const error = new Error("URL is too long.");
    error.status = 400;
    throw error;
  }

  const candidate = /^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`;

  try {
    const parsed = new URL(candidate);
    if (!["http:", "https:"].includes(parsed.protocol)) {
      throw new Error("Only HTTP and HTTPS protocols are supported.");
    }
    if (!parsed.hostname || parsed.hostname === "localhost") {
      throw new Error("Provide a public hostname.");
    }
  } catch (error) {
    const validationError = new Error(`Invalid URL: ${error.message}`);
    validationError.status = 400;
    throw validationError;
  }

  return { url: trimmed };
}

module.exports = {
  validateScanRequest
};

