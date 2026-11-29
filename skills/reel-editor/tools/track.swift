// track <video> <out.json> [--fps 3]
// Where the subject is over time, for the Studio's auto reframe: Apple Vision finds the face (or, when no face is
// visible, the person) a few times a second. Writes [[t, cx, cy, w, h], ...] with the box centre and size as fractions
// of the frame (y from the top); a frame with nobody in it is left out. Runs on this Mac, nothing is uploaded.
import AVFoundation
import Foundation
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else {
    FileHandle.standardError.write("usage: track <video> <out.json> [--fps 3]\n".data(using: .utf8)!)
    exit(2)
}
var fps = 3.0
if let i = args.firstIndex(of: "--fps"), i + 1 < args.count, let f = Double(args[i + 1]) { fps = f }
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.maximumSize = CGSize(width: 640, height: 640)
gen.requestedTimeToleranceBefore = CMTime(value: 1, timescale: 30)
gen.requestedTimeToleranceAfter = CMTime(value: 1, timescale: 30)
let duration = CMTimeGetSeconds(asset.duration)
var rows: [[Double]] = []
var t = 0.0
while t < duration {
    if let img = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) {
        let handler = VNImageRequestHandler(cgImage: img, options: [:])
        let faces = VNDetectFaceRectanglesRequest()
        try? handler.perform([faces])
        var box: CGRect? = (faces.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox
        if box == nil {
            let people = VNDetectHumanRectanglesRequest()
            try? handler.perform([people])
            box = (people.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width })?.boundingBox
        }
        if let b = box {   // Vision's origin is bottom-left; ours is top-left
            rows.append([(t * 1000).rounded() / 1000, Double(b.midX), Double(1 - b.midY), Double(b.width), Double(b.height)])
        }
    }
    t += 1.0 / fps
}
let data = try JSONSerialization.data(withJSONObject: rows)
try data.write(to: URL(fileURLWithPath: args[2]))
print("tracked \(rows.count) frames")
