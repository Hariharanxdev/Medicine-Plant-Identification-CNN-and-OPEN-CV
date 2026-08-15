import { useEffect, useRef, useState } from "react";

const API_URL = "http://127.0.0.1:8000/api/predict/";
const REPORT_API_URL = "http://127.0.0.1:8000/api/report/";

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);

  const [cameraOn, setCameraOn] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const intervalRef = useRef(null);
  const loadingRef = useRef(false);

  // ==========================================================
  // IMAGE UPLOAD
  // ==========================================================

  const handleImageChange = (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image file.");
      return;
    }

    if (cameraOn) {
      stopCamera();
    }

    setImage(file);

    const objectUrl = URL.createObjectURL(file);
    setPreview(objectUrl);

    setResult(null);
    setError("");
  };

  // ==========================================================
  // UPLOAD PREDICTION
  // ==========================================================

  const predictUploadedImage = async () => {
    if (!image) {
      setError("Please select an image first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();

    formData.append("image", image, image.name);
    formData.append("source", "upload");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      console.log("UPLOAD RESPONSE:", data);

      if (!response.ok) {
        throw new Error(
          data.error ||
            data.message ||
            data.detail ||
            "Prediction failed."
        );
      }

      setResult(data.result);
    } catch (error) {
      console.error(error);

      setError(
        error.message ||
          "Unable to predict the plant."
      );
    } finally {
      setLoading(false);
    }
  };

  // ==========================================================
  // PDF REPORT
  // ==========================================================

  const downloadPdfReport = async () => {
    if (!image) {
      setError("Please select an image first.");
      return;
    }

    if (!result?.plant) {
      setError(
        "Please predict the plant before downloading the report."
      );
      return;
    }

    try {
      setLoading(true);
      setError("");

      const formData = new FormData();

      formData.append("image", image, image.name);
      formData.append("source", "upload");

      const response = await fetch(
        REPORT_API_URL,
        {
          method: "POST",
          body: formData,
        }
      );

      if (!response.ok) {
        let message = "Unable to generate PDF.";

        try {
          const data = await response.json();

          message =
            data.error ||
            data.message ||
            data.detail ||
            message;
        } catch {
          // Response was not JSON
        }

        throw new Error(message);
      }

      const blob = await response.blob();

      const url =
        window.URL.createObjectURL(blob);

      const link =
        document.createElement("a");

      link.href = url;

      link.download =
        `${result.plant}_medicinal_plant_report.pdf`;

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error(
        "PDF error:",
        error
      );

      setError(
        error.message ||
          "Unable to generate PDF."
      );
    } finally {
      setLoading(false);
    }
  };

  // ==========================================================
  // CAMERA
  // ==========================================================

  const startCamera = async () => {
    try {
      setError("");
      setResult(null);

      if (
        !navigator.mediaDevices ||
        !navigator.mediaDevices.getUserMedia
      ) {
        throw new Error(
          "Camera is not supported by this browser."
        );
      }

      const stream =
        await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: {
              ideal: "environment",
            },
            width: {
              ideal: 1280,
            },
            height: {
              ideal: 720,
            },
          },
          audio: false,
        });

      streamRef.current = stream;

      setCameraOn(true);
    } catch (error) {
      console.error(error);

      setCameraOn(false);

      setError(
        error.message ||
          "Unable to access camera."
      );
    }
  };

  // ==========================================================
  // ATTACH CAMERA STREAM
  // ==========================================================

  useEffect(() => {
    if (
      cameraOn &&
      videoRef.current &&
      streamRef.current
    ) {
      const video = videoRef.current;

      video.srcObject =
        streamRef.current;

      video.play().catch((error) => {
        console.error(
          "Video error:",
          error
        );
      });
    }
  }, [cameraOn]);

  // ==========================================================
  // STOP CAMERA
  // ==========================================================

  const stopCamera = () => {
    if (intervalRef.current) {
      clearInterval(
        intervalRef.current
      );

      intervalRef.current = null;
    }

    if (streamRef.current) {
      streamRef.current
        .getTracks()
        .forEach((track) => {
          track.stop();
        });

      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.srcObject =
        null;
    }

    loadingRef.current = false;

    setLoading(false);
    setCameraOn(false);
  };

  // ==========================================================
  // CAPTURE CAMERA FRAME
  // ==========================================================

  const captureFrame = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;

    if (!video || !canvas) {
      return null;
    }

    if (
      video.readyState <
      HTMLMediaElement.HAVE_CURRENT_DATA
    ) {
      return null;
    }

    if (
      video.videoWidth === 0 ||
      video.videoHeight === 0
    ) {
      return null;
    }

    canvas.width =
      video.videoWidth;

    canvas.height =
      video.videoHeight;

    const context =
      canvas.getContext("2d");

    if (!context) {
      return null;
    }

    context.drawImage(
      video,
      0,
      0,
      canvas.width,
      canvas.height
    );

    return new Promise((resolve) => {
      canvas.toBlob(
        (blob) => {
          resolve(blob);
        },
        "image/jpeg",
        0.9
      );
    });
  };

  // ==========================================================
  // CAMERA PREDICTION
  // ==========================================================

  const predictCameraFrame =
    async () => {
      if (!cameraOn) return;

      if (loadingRef.current) {
        return;
      }

      try {
        loadingRef.current = true;

        setLoading(true);

        const blob =
          await captureFrame();

        if (!blob) {
          return;
        }

        const formData =
          new FormData();

        formData.append(
          "image",
          blob,
          "camera-frame.jpg"
        );

        formData.append(
          "source",
          "camera"
        );

        const response =
          await fetch(
            API_URL,
            {
              method: "POST",
              body: formData,
            }
          );

        const data =
          await response.json();

        console.log(
          "CAMERA RESPONSE:",
          data
        );

        if (!response.ok) {
          throw new Error(
            data.error ||
              data.message ||
              data.detail ||
              "Camera prediction failed."
          );
        }

        if (!data.result) {
          return;
        }

        setResult(data.result);

        setError("");
      } catch (error) {
        console.error(
          "Camera prediction error:",
          error
        );

        setError(
          error.message ||
            "Camera prediction failed."
        );
      } finally {
        loadingRef.current = false;

        setLoading(false);
      }
    };

  // ==========================================================
  // LIVE CAMERA TIMER
  // ==========================================================

  useEffect(() => {
    if (!cameraOn) return;

    const timeoutId =
      setTimeout(() => {
        predictCameraFrame();

        intervalRef.current =
          setInterval(
            () => {
              predictCameraFrame();
            },
            3000
          );
      }, 1500);

    return () => {
      clearTimeout(timeoutId);

      if (intervalRef.current) {
        clearInterval(
          intervalRef.current
        );

        intervalRef.current = null;
      }
    };
  }, [cameraOn]);

  // ==========================================================
  // CLEANUP
  // ==========================================================

  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        clearInterval(
          intervalRef.current
        );
      }

      if (streamRef.current) {
        streamRef.current
          .getTracks()
          .forEach((track) => {
            track.stop();
          });
      }
    };
  }, []);

  // ==========================================================
  // CONFIDENCE
  // ==========================================================

  const getConfidenceInfo = (
    confidence
  ) => {
    const value =
      Number(confidence) || 0;

    if (value >= 80) {
      return {
        label: "High confidence",
        className:
          "confidence-high",
      };
    }

    if (value >= 60) {
      return {
        label: "Moderate confidence",
        className:
          "confidence-medium",
      };
    }

    return {
      label: "Low confidence",
      className:
        "confidence-low",
    };
  };

  // ==========================================================
  // MEDICINAL USES
  // ==========================================================

  const renderUses = (uses) => {
    if (!uses) {
      return (
        <span className="muted">
          Information unavailable
        </span>
      );
    }

    if (Array.isArray(uses)) {
      return (
        <ul className="uses-list">
          {uses.map(
            (use, index) => (
              <li key={index}>
                {use}
              </li>
            )
          )}
        </ul>
      );
    }

    if (
      typeof uses === "object"
    ) {
      return (
        <p>
          {JSON.stringify(uses)}
        </p>
      );
    }

    return <p>{String(uses)}</p>;
  };

  const confidenceInfo =
    getConfidenceInfo(
      result?.confidence
    );

  // ==========================================================
  // UI
  // ==========================================================

  return (
    <div className="app-shell">

      {/* ====================================================
          Decorative background
      ==================================================== */}

      <div className="background-orb orb-one" />
      <div className="background-orb orb-two" />
      <div className="background-grid" />

      <main className="main-container">

        {/* ==================================================
            HEADER
        ================================================== */}

        <header className="hero">

          <div className="brand-badge">
            <span className="brand-icon">
              🌿
            </span>

            <span>
              HERB<span>AI</span>
            </span>
          </div>

          <div className="ai-badge">
            <span className="status-dot" />
            AI POWERED
          </div>

          <h1>
            Medicinal Plant
            <span>
              Identifier
            </span>
          </h1>

          <p className="hero-description">
            Identify medicinal plants using
            computer vision and AI.
            Discover their scientific identity
            and traditional medicinal information.
          </p>

          <div className="tech-tags">
            <span>
              MobileNetV2
            </span>

            <span>
              OpenCV
            </span>

            <span>
              Django REST
            </span>

            <span>
              Computer Vision
            </span>
          </div>

        </header>


        {/* ==================================================
            INPUT AREA
        ================================================== */}

        <section className="input-grid">

          {/* ==================================================
              UPLOAD CARD
          ================================================== */}

          {!cameraOn && (
            <div className="feature-card">

              <div className="card-top">

                <div className="card-icon upload-icon">
                  ↑
                </div>

                <div>
                  <p className="eyebrow">
                    IMAGE ANALYSIS
                  </p>

                  <h2>
                    Upload a plant
                  </h2>
                </div>

              </div>

              <p className="card-description">
                Upload a clear image of a
                medicinal plant leaf for
                AI identification.
              </p>

              {preview ? (
                <div className="image-preview-box">

                  <img
                    src={preview}
                    alt="Selected plant"
                  />

                  <div className="preview-overlay">
                    <span>
                      Image ready
                    </span>
                  </div>

                </div>
              ) : (
                <label
                  htmlFor="plant-image"
                  className="upload-zone"
                >

                  <div className="upload-cloud">
                    ↑
                  </div>

                  <strong>
                    Choose plant image
                  </strong>

                  <span>
                    JPG, PNG or WEBP
                  </span>

                  <small>
                    Click to browse
                  </small>

                </label>
              )}

              <input
                id="plant-image"
                type="file"
                accept="image/*"
                onChange={
                  handleImageChange
                }
                hidden
              />

              {image && (
                <div className="selected-file">
                  <span>✓</span>
                  {image.name}
                </div>
              )}

              <button
                className="primary-button"
                onClick={
                  predictUploadedImage
                }
                disabled={
                  loading || !image
                }
              >
                {loading
                  ? "Analyzing..."
                  : "Identify Plant"}
                <span>→</span>
              </button>

            </div>
          )}


          {/* ==================================================
              CAMERA CARD
          ================================================== */}

          <div className="feature-card camera-card">

            <div className="card-top">

              <div className="card-icon camera-icon">
                ◉
              </div>

              <div>
                <p className="eyebrow">
                  LIVE ANALYSIS
                </p>

                <h2>
                  Camera scan
                </h2>
              </div>

            </div>

            <p className="card-description">
              Use your camera for continuous
              real-time plant recognition.
            </p>

            {cameraOn ? (
              <>
                <div className="camera-frame">

                  <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    muted
                  />

                  <div className="camera-corners">
                    <span />
                    <span />
                    <span />
                    <span />
                  </div>

                  <div className="camera-live">
                    <span className="live-dot" />
                    LIVE
                  </div>

                  <div className="camera-instruction">
                    Position leaf inside frame
                  </div>

                </div>

                <canvas
                  ref={canvasRef}
                  style={{
                    display: "none",
                  }}
                />

                <button
                  className="danger-button"
                  onClick={
                    stopCamera
                  }
                >
                  Stop camera
                </button>

                <div className="camera-info">
                  <span className="pulse-dot" />
                  Scanning every 3 seconds
                </div>
              </>
            ) : (
              <div className="camera-placeholder">

                <div className="camera-visual">
                  <div className="camera-lens">
                    <span />
                  </div>
                </div>

                <span>
                  Camera ready
                </span>

                <button
                  className="secondary-button"
                  onClick={
                    startCamera
                  }
                >
                  Start camera
                  <span>→</span>
                </button>

              </div>
            )}

          </div>

        </section>


        {/* ==================================================
            LOADING
        ================================================== */}

        {loading && (
          <div className="loading-bar">

            <div className="loading-spinner" />

            <div>
              <strong>
                Analyzing plant...
              </strong>

              <span>
                AI is processing the image
              </span>
            </div>

          </div>
        )}


        {/* ==================================================
            ERROR
        ================================================== */}

        {error && (
          <div className="error-box">

            <span className="error-icon">
              !
            </span>

            <div>
              <strong>
                Something went wrong
              </strong>

              <p>
                {error}
              </p>
            </div>

          </div>
        )}


        {/* ==================================================
            RESULT
        ================================================== */}

        {result && (

          <section className="result-card">

            {!result.plant ? (

              <div className="empty-result">

                <div className="empty-icon">
                  🔍
                </div>

                <h2>
                  No clear plant detected
                </h2>

                <p>
                  {result.message ||
                    "Place a clear leaf inside the camera frame and try again."}
                </p>

              </div>

            ) : (

              <>

                {/* RESULT HEADER */}

                <div className="result-header">

                  <div>

                    <p className="eyebrow">
                      IDENTIFICATION RESULT
                    </p>

                    <h2>
                      Plant identified
                    </h2>

                  </div>

                  <div className="verified-badge">
                    ✓ Verified
                  </div>

                </div>


                {/* PLANT IDENTITY */}

                <div className="plant-identity">

                  <div className="plant-symbol">
                    🌱
                  </div>

                  <div className="plant-name-block">

                    <h1>
                      {result.plant}
                    </h1>

                    <p>
                      {result.scientific_name ||
                        "Scientific name unavailable"}
                    </p>

                  </div>

                  <div className="confidence-card">

                    <span>
                      CONFIDENCE
                    </span>

                    <strong>
                      {result.confidence}%
                    </strong>

                    <small
                      className={
                        confidenceInfo.className
                      }
                    >
                      {confidenceInfo.label}
                    </small>

                  </div>

                </div>


                {/* CONFIDENCE BAR */}

                <div className="confidence-section">

                  <div className="confidence-track">

                    <div
                      className="confidence-fill"
                      style={{
                        width: `${Math.min(
                          Number(
                            result.confidence
                          ) || 0,
                          100
                        )}%`,
                      }}
                    />

                  </div>

                </div>


                {/* INFORMATION GRID */}

                <div className="information-grid">

                  <div className="information-card">

                    <div className="information-icon">
                      🔬
                    </div>

                    <div>
                      <span>
                        SCIENTIFIC NAME
                      </span>

                      <strong>
                        {result.scientific_name ||
                          "Information unavailable"}
                      </strong>
                    </div>

                  </div>


                  <div className="information-card uses-card">

                    <div className="information-icon">
                      ✚
                    </div>

                    <div>

                      <span>
                        MEDICINAL USES
                      </span>

                      <div>
                        {renderUses(
                          result.uses
                        )}
                      </div>

                    </div>

                  </div>

                </div>


                {/* ACTIONS */}

                {!cameraOn && (
                  <div className="result-actions">

                    <button
                      className="pdf-button"
                      onClick={
                        downloadPdfReport
                      }
                      disabled={loading}
                    >
                      <span className="pdf-icon">
                        ↓
                      </span>

                      {loading
                        ? "Generating report..."
                        : "Download PDF Report"}

                      <span>
                        →
                      </span>
                    </button>

                  </div>
                )}


                {/* LOW CONFIDENCE */}

                {Number(
                  result.confidence
                ) < 60 && (

                  <div className="warning-box">
                    <span>
                      ⚠
                    </span>

                    <p>
                      Confidence is low.
                      Try a clearer image or
                      move the camera closer
                      to the leaf.
                    </p>
                  </div>

                )}

              </>
            )}

          </section>
        )}


        {/* ==================================================
            FOOTER
        ================================================== */}

        <footer className="footer">

          <div>
            <span className="footer-leaf">
              🌿
            </span>

            HERBAI
          </div>

          <span>
            AI-powered medicinal plant
            identification
          </span>

        </footer>

      </main>


      {/* ====================================================
          PAGE STYLES
      ==================================================== */}

      <style>{`

        * {
          box-sizing: border-box;
        }

        body {
          margin: 0;
          background: #f4f8f5;
          font-family:
            Inter,
            ui-sans-serif,
            system-ui,
            -apple-system,
            BlinkMacSystemFont,
            "Segoe UI",
            sans-serif;
        }

        button,
        input {
          font-family: inherit;
        }

        .app-shell {
          min-height: 100vh;
          position: relative;
          overflow: hidden;
          color: #17372a;
          background:
            radial-gradient(
              circle at 10% 5%,
              rgba(41, 151, 96, 0.14),
              transparent 28%
            ),
            radial-gradient(
              circle at 90% 90%,
              rgba(22, 163, 74, 0.10),
              transparent 30%
            ),
            linear-gradient(
              135deg,
              #f5faf7 0%,
              #edf7f1 50%,
              #e3f2e8 100%
            );
        }

        .background-grid {
          position: absolute;
          inset: 0;
          opacity: 0.22;
          background-image:
            linear-gradient(
              rgba(25, 135, 84, 0.035) 1px,
              transparent 1px
            ),
            linear-gradient(
              90deg,
              rgba(25, 135, 84, 0.035) 1px,
              transparent 1px
            );
          background-size: 45px 45px;
          pointer-events: none;
        }

        .background-orb {
          position: absolute;
          border-radius: 50%;
          filter: blur(2px);
          pointer-events: none;
        }

        .orb-one {
          width: 280px;
          height: 280px;
          top: -100px;
          right: -80px;
          background:
            rgba(52, 168, 113, 0.10);
        }

        .orb-two {
          width: 220px;
          height: 220px;
          bottom: -80px;
          left: -70px;
          background:
            rgba(16, 185, 129, 0.09);
        }

        .main-container {
          position: relative;
          z-index: 2;
          width: min(
            1120px,
            calc(100% - 36px)
          );
          margin: 0 auto;
          padding: 55px 0 30px;
        }

        .hero {
          text-align: center;
          margin-bottom: 42px;
        }

        .brand-badge {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          color: #176b45;
          font-size: 14px;
          font-weight: 800;
          letter-spacing: 2px;
          margin-bottom: 14px;
        }

        .brand-badge span span {
          color: #35a56e;
        }

        .brand-icon {
          font-size: 24px;
          letter-spacing: 0;
        }

        .ai-badge {
          display: flex;
          width: fit-content;
          margin: 0 auto 15px;
          align-items: center;
          gap: 7px;
          padding: 6px 11px;
          border: 1px solid #cae8d6;
          border-radius: 999px;
          background: rgba(255,255,255,0.65);
          color: #278053;
          font-size: 10px;
          font-weight: 800;
          letter-spacing: 1.2px;
        }

        .status-dot,
        .live-dot,
        .pulse-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: #2ca56a;
          display: inline-block;
          box-shadow:
            0 0 0 4px
            rgba(44,165,106,0.10);
        }

        .hero h1 {
          margin: 0;
          color: #163d2c;
          font-size: clamp(38px, 6vw, 64px);
          line-height: 0.98;
          letter-spacing: -2.5px;
          font-weight: 800;
        }

        .hero h1 span {
          display: block;
          color: #29935e;
        }

        .hero-description {
          max-width: 650px;
          margin: 22px auto 18px;
          color: #668072;
          line-height: 1.7;
          font-size: 15px;
        }

        .tech-tags {
          display: flex;
          justify-content: center;
          flex-wrap: wrap;
          gap: 8px;
        }

        .tech-tags span {
          padding: 6px 10px;
          border-radius: 7px;
          background: rgba(255,255,255,0.72);
          border: 1px solid #dcebe1;
          color: #608071;
          font-size: 10px;
          font-weight: 700;
        }

        .input-grid {
          display: grid;
          grid-template-columns:
            repeat(2, minmax(0, 1fr));
          gap: 18px;
        }

        .feature-card,
        .result-card {
          background:
            rgba(255,255,255,0.86);
          border: 1px solid
            rgba(214,232,220,0.9);
          border-radius: 22px;
          box-shadow:
            0 18px 55px
            rgba(35,82,56,0.07);
          backdrop-filter: blur(15px);
        }

        .feature-card {
          padding: 25px;
        }

        .card-top {
          display: flex;
          align-items: center;
          gap: 13px;
        }

        .card-icon {
          width: 43px;
          height: 43px;
          display: grid;
          place-items: center;
          border-radius: 13px;
          font-size: 21px;
          font-weight: 800;
        }

        .upload-icon {
          background: #e6f5eb;
          color: #248353;
        }

        .camera-icon {
          background: #e9f2ed;
          color: #297351;
        }

        .eyebrow {
          margin: 0 0 4px;
          color: #82a091;
          font-size: 9px;
          font-weight: 800;
          letter-spacing: 1.5px;
        }

        .feature-card h2 {
          margin: 0;
          color: #214936;
          font-size: 19px;
        }

        .card-description {
          color: #789084;
          font-size: 13px;
          line-height: 1.6;
          margin: 18px 0;
        }

        .upload-zone {
          min-height: 235px;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          border: 1.5px dashed #b8d8c5;
          border-radius: 16px;
          background: #f8fcf9;
          cursor: pointer;
          transition: 0.2s ease;
        }

        .upload-zone:hover {
          border-color: #43a870;
          background: #f1faf4;
        }

        .upload-cloud {
          width: 48px;
          height: 48px;
          display: grid;
          place-items: center;
          margin-bottom: 13px;
          border-radius: 14px;
          background: #e1f3e8;
          color: #268657;
          font-size: 25px;
          font-weight: 700;
        }

        .upload-zone strong {
          color: #2b5843;
          font-size: 14px;
        }

        .upload-zone span {
          margin-top: 6px;
          color: #8ba197;
          font-size: 11px;
        }

        .upload-zone small {
          margin-top: 15px;
          color: #3d9565;
          font-size: 11px;
          font-weight: 700;
        }

        .image-preview-box {
          height: 235px;
          position: relative;
          overflow: hidden;
          border-radius: 16px;
          background: #eaf3ed;
        }

        .image-preview-box img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .preview-overlay {
          position: absolute;
          left: 12px;
          bottom: 12px;
          padding: 6px 10px;
          border-radius: 7px;
          background: rgba(22,61,44,0.85);
          color: white;
          font-size: 10px;
          font-weight: 700;
        }

        .selected-file {
          display: flex;
          align-items: center;
          gap: 7px;
          margin-top: 10px;
          color: #57806a;
          font-size: 11px;
          overflow: hidden;
          white-space: nowrap;
          text-overflow: ellipsis;
        }

        .selected-file span {
          color: #2d9c62;
          font-weight: 800;
        }

        .primary-button,
        .secondary-button,
        .pdf-button,
        .danger-button {
          width: 100%;
          border: 0;
          border-radius: 11px;
          padding: 13px 16px;
          font-weight: 800;
          font-size: 13px;
          cursor: pointer;
          transition: 0.2s ease;
        }

        .primary-button {
          margin-top: 15px;
          color: white;
          background:
            linear-gradient(
              135deg,
              #217d4f,
              #32a36a
            );
          box-shadow:
            0 8px 20px
            rgba(40,145,91,0.17);
        }

        .primary-button:hover {
          transform: translateY(-1px);
          box-shadow:
            0 11px 25px
            rgba(40,145,91,0.22);
        }

        .primary-button:disabled,
        .pdf-button:disabled {
          opacity: 0.55;
          cursor: not-allowed;
          transform: none;
        }

        .primary-button span,
        .secondary-button span,
        .pdf-button > span:last-child {
          float: right;
        }

        .camera-frame {
          height: 235px;
          position: relative;
          overflow: hidden;
          border-radius: 16px;
          background: #13231c;
        }

        .camera-frame video {
          width: 100%;
          height: 100%;
          object-fit: cover;
          display: block;
        }

        .camera-corners {
          position: absolute;
          inset: 20%;
          pointer-events: none;
        }

        .camera-corners span {
          position: absolute;
          width: 25px;
          height: 25px;
          border-color: white;
          border-style: solid;
        }

        .camera-corners span:nth-child(1) {
          top: 0;
          left: 0;
          border-width: 2px 0 0 2px;
        }

        .camera-corners span:nth-child(2) {
          top: 0;
          right: 0;
          border-width: 2px 2px 0 0;
        }

        .camera-corners span:nth-child(3) {
          bottom: 0;
          left: 0;
          border-width: 0 0 2px 2px;
        }

        .camera-corners span:nth-child(4) {
          bottom: 0;
          right: 0;
          border-width: 0 2px 2px 0;
        }

        .camera-live {
          position: absolute;
          top: 12px;
          left: 12px;
          display: flex;
          align-items: center;
          gap: 7px;
          padding: 5px 8px;
          border-radius: 6px;
          color: white;
          background:
            rgba(0,0,0,0.5);
          font-size: 9px;
          font-weight: 800;
          letter-spacing: 1px;
        }

        .camera-instruction {
          position: absolute;
          bottom: 12px;
          left: 50%;
          transform: translateX(-50%);
          padding: 7px 11px;
          border-radius: 7px;
          background:
            rgba(0,0,0,0.55);
          color: white;
          font-size: 10px;
          white-space: nowrap;
        }

        .camera-placeholder {
          height: 235px;
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
          border-radius: 16px;
          background:
            linear-gradient(
              145deg,
              #f2f8f4,
              #e9f4ed
            );
          border: 1px solid #dcebe1;
        }

        .camera-visual {
          width: 76px;
          height: 76px;
          display: grid;
          place-items: center;
          border-radius: 23px;
          background: #dcefe4;
          margin-bottom: 12px;
        }

        .camera-lens {
          width: 38px;
          height: 38px;
          display: grid;
          place-items: center;
          border-radius: 50%;
          border: 3px solid #388e60;
        }

        .camera-lens span {
          width: 13px;
          height: 13px;
          border-radius: 50%;
          background: #388e60;
        }

        .camera-placeholder > span {
          color: #5c7e6c;
          font-size: 12px;
          margin-bottom: 15px;
        }

        .secondary-button {
          width: auto;
          min-width: 165px;
          color: white;
          background: #247c50;
        }

        .secondary-button span {
          margin-left: 25px;
        }

        .danger-button {
          margin-top: 12px;
          color: #a43f3f;
          background: #fff0f0;
        }

        .camera-info {
          display: flex;
          justify-content: center;
          align-items: center;
          gap: 7px;
          margin-top: 11px;
          color: #6c8879;
          font-size: 10px;
        }

        .loading-bar {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-top: 18px;
          padding: 14px 17px;
          border-radius: 14px;
          border: 1px solid #d6eadc;
          background: rgba(255,255,255,0.8);
        }

        .loading-spinner {
          width: 22px;
          height: 22px;
          border: 3px solid #d5eadd;
          border-top-color: #2b9962;
          border-radius: 50%;
          animation:
            spin 0.8s linear infinite;
        }

        @keyframes spin {
          to {
            transform: rotate(360deg);
          }
        }

        .loading-bar strong {
          display: block;
          color: #315c47;
          font-size: 12px;
        }

        .loading-bar span {
          display: block;
          color: #83988c;
          margin-top: 3px;
          font-size: 10px;
        }

        .error-box {
          display: flex;
          gap: 12px;
          align-items: flex-start;
          margin-top: 18px;
          padding: 14px 16px;
          border-radius: 13px;
          background: #fff4f3;
          border: 1px solid #f1d6d3;
        }

        .error-icon {
          width: 25px;
          height: 25px;
          display: grid;
          place-items: center;
          flex: 0 0 auto;
          border-radius: 50%;
          background: #e55c56;
          color: white;
          font-weight: 800;
        }

        .error-box strong {
          color: #9e413c;
          font-size: 12px;
        }

        .error-box p {
          margin: 3px 0 0;
          color: #aa6965;
          font-size: 11px;
        }

        .result-card {
          margin-top: 20px;
          padding: 28px;
        }

        .result-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 15px;
          margin-bottom: 22px;
        }

        .result-header h2 {
          margin: 0;
          color: #1f4935;
          font-size: 21px;
        }

        .verified-badge {
          padding: 7px 10px;
          border-radius: 999px;
          color: #27784e;
          background: #e8f6ed;
          border: 1px solid #cce9d6;
          font-size: 10px;
          font-weight: 800;
        }

        .plant-identity {
          display: grid;
          grid-template-columns: auto 1fr auto;
          align-items: center;
          gap: 17px;
          padding: 20px;
          border-radius: 17px;
          background:
            linear-gradient(
              135deg,
              #f1f9f4,
              #eaf5ee
            );
          border: 1px solid #d9ebe0;
        }

        .plant-symbol {
          width: 62px;
          height: 62px;
          display: grid;
          place-items: center;
          border-radius: 17px;
          background: white;
          font-size: 31px;
          box-shadow:
            0 5px 18px
            rgba(42,101,68,0.08);
        }

        .plant-name-block h1 {
          margin: 0;
          color: #1d5039;
          font-size: 29px;
          letter-spacing: -0.5px;
        }

        .plant-name-block p {
          margin: 5px 0 0;
          color: #719080;
          font-size: 13px;
          font-style: italic;
        }

        .confidence-card {
          min-width: 130px;
          padding: 11px 14px;
          border-radius: 12px;
          background: white;
          text-align: right;
          border: 1px solid #dfede4;
        }

        .confidence-card span {
          display: block;
          color: #90a49a;
          font-size: 8px;
          font-weight: 800;
          letter-spacing: 1px;
        }

        .confidence-card strong {
          display: block;
          margin-top: 3px;
          color: #278557;
          font-size: 23px;
        }

        .confidence-card small {
          font-size: 9px;
          font-weight: 800;
        }

        .confidence-high {
          color: #278557;
        }

        .confidence-medium {
          color: #b5822e;
        }

        .confidence-low {
          color: #c75a54;
        }

        .confidence-section {
          margin: 18px 0 22px;
        }

        .confidence-track {
          height: 7px;
          overflow: hidden;
          border-radius: 999px;
          background: #dcebe2;
        }

        .confidence-fill {
          height: 100%;
          border-radius: inherit;
          background:
            linear-gradient(
              90deg,
              #62bd88,
              #248456
            );
          transition: width 0.5s ease;
        }

        .information-grid {
          display: grid;
          grid-template-columns:
            minmax(0, 0.8fr)
            minmax(0, 1.2fr);
          gap: 13px;
        }

        .information-card {
          display: flex;
          gap: 12px;
          align-items: flex-start;
          padding: 18px;
          border-radius: 15px;
          background: #fafdfb;
          border: 1px solid #dfede4;
        }

        .information-icon {
          width: 37px;
          height: 37px;
          flex: 0 0 auto;
          display: grid;
          place-items: center;
          border-radius: 10px;
          background: #e7f4eb;
          font-size: 17px;
        }

        .information-card > div:last-child {
          min-width: 0;
        }

        .information-card span {
          display: block;
          margin-bottom: 6px;
          color: #8ba197;
          font-size: 8px;
          font-weight: 800;
          letter-spacing: 1.1px;
        }

        .information-card strong {
          color: #345d48;
          font-size: 13px;
          line-height: 1.5;
        }

        .uses-list {
          margin: 0;
          padding-left: 18px;
          color: #5d776a;
          font-size: 12px;
          line-height: 1.7;
        }

        .information-card p {
          margin: 0;
          color: #5d776a;
          font-size: 12px;
          line-height: 1.7;
        }

        .muted {
          color: #94a59d;
        }

        .result-actions {
          margin-top: 18px;
        }

        .pdf-button {
          color: white;
          background:
            linear-gradient(
              135deg,
              #176b45,
              #29945f
            );
          box-shadow:
            0 8px 22px
            rgba(35,128,81,0.16);
        }

        .pdf-icon {
          float: left;
          font-size: 17px;
        }

        .warning-box {
          display: flex;
          gap: 10px;
          margin-top: 15px;
          padding: 12px 14px;
          border-radius: 10px;
          background: #fff8e7;
          border: 1px solid #f2dfb3;
          color: #92702b;
        }

        .warning-box p {
          margin: 0;
          font-size: 11px;
          line-height: 1.5;
        }

        .empty-result {
          padding: 35px 20px;
          text-align: center;
        }

        .empty-icon {
          font-size: 38px;
        }

        .empty-result h2 {
          color: #4c6c5b;
          font-size: 18px;
          margin: 12px 0 7px;
        }

        .empty-result p {
          max-width: 450px;
          margin: auto;
          color: #83988c;
          font-size: 12px;
          line-height: 1.6;
        }

        .footer {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-top: 25px;
          padding: 15px 5px;
          color: #84998e;
          font-size: 10px;
        }

        .footer > div {
          display: flex;
          align-items: center;
          gap: 6px;
          color: #4e7d63;
          font-weight: 800;
          letter-spacing: 1px;
        }

        .footer-leaf {
          font-size: 16px;
        }

        @media (max-width: 760px) {

          .main-container {
            width:
              min(
                calc(100% - 24px),
                600px
              );
            padding-top: 30px;
          }

          .hero {
            margin-bottom: 28px;
          }

          .hero h1 {
            font-size: 43px;
            letter-spacing: -1.8px;
          }

          .input-grid {
            grid-template-columns: 1fr;
          }

          .plant-identity {
            grid-template-columns: auto 1fr;
          }

          .confidence-card {
            grid-column: 1 / -1;
            text-align: left;
          }

          .information-grid {
            grid-template-columns: 1fr;
          }

          .result-card {
            padding: 19px;
          }

          .result-header {
            align-items: flex-start;
          }

          .footer {
            flex-direction: column;
            gap: 8px;
          }
        }

        @media (max-width: 480px) {

          .main-container {
            width:
              calc(100% - 18px);
          }

          .feature-card {
            padding: 18px;
          }

          .hero h1 {
            font-size: 36px;
          }

          .hero-description {
            font-size: 13px;
          }

          .tech-tags span {
            font-size: 9px;
          }

          .plant-identity {
            grid-template-columns: 1fr;
            text-align: center;
          }

          .plant-symbol {
            margin: auto;
          }

          .confidence-card {
            text-align: center;
            width: 100%;
          }

          .result-header {
            flex-direction: column;
          }

        }

      `}</style>

    </div>
  );
}

export default App;