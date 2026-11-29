// cutout <in.mp4> <out_mask.mp4> [--quality accurate|balanced|fast] [--smooth 0.5]
// Cuts the speaker out of a video with Apple's on-device person segmentation (Vision, no download, no upload).
// Writes a grayscale mask video (white = person) with the same size, fps and frame count as the input.
// --smooth blends each mask with the previous one (0 = none, 0.5 default) so edges don't flicker frame to frame.
import AVFoundation
import CoreImage
import Vision

func die(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }

var args = Array(CommandLine.arguments.dropFirst())
guard args.count >= 2 else { die("usage: cutout <in.mp4> <out_mask.mp4> [--quality accurate|balanced|fast] [--smooth 0.5]") }
let inURL = URL(fileURLWithPath: args.removeFirst()), outURL = URL(fileURLWithPath: args.removeFirst())
var quality = VNGeneratePersonSegmentationRequest.QualityLevel.accurate
var smooth: Float = 0.5
while !args.isEmpty {
  let a = args.removeFirst()
  if a == "--quality", let v = args.first { args.removeFirst()
    quality = v == "fast" ? .fast : (v == "balanced" ? .balanced : .accurate) }
  else if a == "--smooth", let v = args.first { args.removeFirst(); smooth = Float(v) ?? 0.5 }
}

let asset = AVURLAsset(url: inURL)
let sem = DispatchSemaphore(value: 0)
var track: AVAssetTrack?
Task { track = try? await asset.loadTracks(withMediaType: .video).first; sem.signal() }
sem.wait()
guard let vt = track else { die("no video track in \(inURL.path)") }
var size = CGSize.zero, fps: Float = 30
Task { size = (try? await vt.load(.naturalSize)) ?? .zero; fps = (try? await vt.load(.nominalFrameRate)) ?? 30; sem.signal() }
sem.wait()
let W = Int(size.width), H = Int(size.height)

let reader = try! AVAssetReader(asset: asset)
let rout = AVAssetReaderTrackOutput(track: vt, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
reader.add(rout)
try? FileManager.default.removeItem(at: outURL)
let writer = try! AVAssetWriter(outputURL: outURL, fileType: .mp4)
let win = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 12_000_000]])
win.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: win, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
writer.add(win)
reader.startReading(); writer.startWriting(); writer.startSession(atSourceTime: .zero)

let ctx = CIContext()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = quality
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
var prev: CIImage?
var n = 0
while let sb = rout.copyNextSampleBuffer(), let px = CMSampleBufferGetImageBuffer(sb) {
  let pts = CMSampleBufferGetPresentationTimeStamp(sb)
  try? VNImageRequestHandler(cvPixelBuffer: px, options: [:]).perform([req])
  var mask = CIImage(color: .black).cropped(to: CGRect(x: 0, y: 0, width: W, height: H))
  if let m = req.results?.first?.pixelBuffer {
    let mi = CIImage(cvPixelBuffer: m)
    mask = mi.transformed(by: CGAffineTransform(scaleX: CGFloat(W) / mi.extent.width, y: CGFloat(H) / mi.extent.height))
  }
  if let p = prev, smooth > 0 {   // temporal blend: mix with the previous mask
    mask = mask.applyingFilter("CIDissolveTransition", parameters: ["inputTargetImage": p, "inputTime": smooth]).cropped(to: mask.extent)
  }
  prev = mask
  while !win.isReadyForMoreMediaData { usleep(2000) }
  var out: CVPixelBuffer?
  CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &out)
  ctx.render(mask, to: out!)
  adaptor.append(out!, withPresentationTime: pts)
  n += 1
  if n % 150 == 0 { print("  \(n) frames") }
}
win.markAsFinished()
writer.finishWriting { sem.signal() }
sem.wait()
if writer.status != .completed { die("write failed: \(writer.error?.localizedDescription ?? "?")") }
print("mask: \(outURL.path) (\(n) frames, \(W)x\(H), \(fps) fps)")
