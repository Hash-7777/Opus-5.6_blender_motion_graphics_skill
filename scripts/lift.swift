// Copyright (c) 2026 Seif Hashish. MIT License.
// Cuts the subjects out of a still, with what every Mac from version 14 on already has:  swiftc -O lift.swift -o lift; ./lift still.png mask     gives mask-1.pgm, mask-2.pgm, white where the subject is
import Vision
import CoreVideo
import Foundation
let a = CommandLine.arguments; let h = VNImageRequestHandler(url: URL(fileURLWithPath: a[1])); let r = VNGenerateForegroundInstanceMaskRequest(); try h.perform([r])
guard let o = r.results?.first else { print(a[1], "nothing found"); exit(1) }
for i in o.allInstances {
    let b = try o.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: h); CVPixelBufferLockBaseAddress(b, .readOnly); let w = CVPixelBufferGetWidth(b), t = CVPixelBufferGetHeight(b), row = CVPixelBufferGetBytesPerRow(b), p = CVPixelBufferGetBaseAddress(b)!
    var out = Data("P5 \(w) \(t) 255\n".utf8); for y in 0..<t { let q = (p + y * row).assumingMemoryBound(to: Float32.self); for x in 0..<w { out.append(UInt8(max(0, min(255, q[x] * 255)))) } }
    try out.write(to: URL(fileURLWithPath: "\(a[2])-\(i).pgm")); print(a[1], i, w, t)
}
