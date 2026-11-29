import Foundation
import Vision
import AppKit
// face <dir of jpgs>: one line per frame: name, face centre x and y (0..1 from the top-left), face width; "none" if no face
let dir = CommandLine.arguments[1]
let files = try! FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasSuffix(".jpg") }.sorted()
for f in files {
    guard let img = NSImage(contentsOfFile: dir + "/" + f), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    if let face = (req.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
        let b = face.boundingBox
        print(f, String(format: "%.3f %.3f %.3f", b.midX, 1 - b.midY, b.width))
    } else { print(f, "none") }
}
