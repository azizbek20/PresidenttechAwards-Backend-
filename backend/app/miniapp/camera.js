// Same long side the Claude engine resizes to; also keeps uploads far under
// Vercel's 4.5 MB request limit.
const MAX_SIDE = 1568;
const QUALITY = 0.85;

export async function cameraState() {
  if (!navigator.mediaDevices?.getUserMedia) return "unsupported";
  try {
    return (await navigator.permissions.query({ name: "camera" })).state;
  } catch {
    return "prompt"; // Permissions API without "camera" (Safari, old WebViews)
  }
}

// facing: "environment" (back) or "user" (front).
export async function startCamera(video, facing = "environment") {
  const stream = await navigator.mediaDevices.getUserMedia({
    // Without a size, Chrome gives 640x480: too little detail for a skin or eye photo.
    video: { facingMode: facing, width: { ideal: 1920 }, height: { ideal: 1080 } },
    audio: false,
  });
  video.srcObject = stream;
  await video.play();
  return stream;
}

export async function hasTwoCameras() {
  try {
    const devices = await navigator.mediaDevices.enumerateDevices();
    return devices.filter((d) => d.kind === "videoinput").length > 1;
  } catch {
    return false;
  }
}

export function stopCamera(stream) {
  for (const track of stream?.getTracks() ?? []) track.stop();
}

export async function toJpeg(source) {
  const isVideo = source instanceof HTMLVideoElement;
  const image = isVideo ? source : await createImageBitmap(source);
  const width = isVideo ? source.videoWidth : image.width;
  const height = isVideo ? source.videoHeight : image.height;
  if (!width || !height) throw new Error("no frame");
  const scale = Math.min(1, MAX_SIDE / Math.max(width, height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
  if (!isVideo) image.close();
  return new Promise((resolve, reject) =>
    canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error("encode"))), "image/jpeg", QUALITY),
  );
}
