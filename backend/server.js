const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const morgan = require("morgan");
require("dotenv").config();

const scanRoutes = require("./routes/scanRoutes");

const app = express();
const PORT = process.env.PORT || 5000;

app.use(helmet());
app.use(cors({ origin: process.env.CORS_ORIGIN || "*" }));
app.use(express.json({ limit: "64kb" }));
app.use(morgan(process.env.NODE_ENV === "production" ? "combined" : "dev"));

app.get("/health", (req, res) => {
  res.status(200).json({
    status: "ok",
    service: "security-header-scanner-api",
    timestamp: new Date().toISOString()
  });
});

app.use("/", scanRoutes);

app.use((req, res) => {
  res.status(404).json({
    error: "Not Found",
    message: `Route ${req.method} ${req.originalUrl} does not exist.`
  });
});

app.use((err, req, res, next) => {
  console.error("[api-error]", err);
  res.status(err.status || 500).json({
    error: err.name || "InternalServerError",
    message: err.message || "Unexpected server error."
  });
});

app.listen(PORT, () => {
  console.log(`Security Header Scanner API listening on port ${PORT}`);
});

