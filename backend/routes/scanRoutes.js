const express = require("express");
const { scanTarget } = require("../scanner/headerScanner");
const { validateScanRequest } = require("../utils/validation");

const router = express.Router();

router.post("/scan", async (req, res, next) => {
  try {
    const { url } = validateScanRequest(req.body);
    const result = await scanTarget(url);
    res.status(200).json(result);
  } catch (error) {
    next(error);
  }
});

module.exports = router;

