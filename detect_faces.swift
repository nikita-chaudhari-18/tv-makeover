import Foundation
import Vision
import AppKit

var out: [String: [[Double]]] = [:]
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path) else { continue }
    guard let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNDetectFaceRectanglesRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    var boxes: [[Double]] = []
    for r in req.results ?? [] {
        let b = r.boundingBox
        let x: Double = Double(b.minX)
        let y: Double = 1.0 - Double(b.maxY)
        let w: Double = Double(b.width)
        let h: Double = Double(b.height)
        boxes.append([x, y, w, h])
    }
    out[(path as NSString).lastPathComponent] = boxes
}
let data = try! JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
