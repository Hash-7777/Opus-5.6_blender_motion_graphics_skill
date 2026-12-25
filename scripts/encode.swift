// Copyright (c) 2026 Seif Hashish. MIT License.
// encode <framesDir> <fps> <out.mov|mp4> [audio.wav]
// Frames are f00001.png ... in order. Writes H.264 High at a high bitrate, then
// adds the audio track if one is given. Frames are decoded on every core at once.
import AVFoundation
import AppKit
import CoreVideo

let args = CommandLine.arguments
guard args.count >= 4 else { print("usage: encode dir fps out [audio]"); exit(1) }
let dir = URL(fileURLWithPath: args[1])
let fps = Int32(args[2])!
let outURL = URL(fileURLWithPath: args[3])
let audioPath = args.count > 4 ? args[4] : nil

let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".png") || $0.hasSuffix(".jpg") }.sorted()
guard let first = NSImage(contentsOf: dir.appendingPathComponent(files[0])),
      let firstCG = first.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("no frames"); exit(1) }
let env = ProcessInfo.processInfo.environment
let W = Int(env["OUT_W"] ?? "") ?? firstCG.width, H = Int(env["OUT_H"] ?? "") ?? firstCG.height

// a .mov name gets a QuickTime file, anything else an MPEG-4 one
let fileType: AVFileType = outURL.pathExtension.lowercased() == "mov" ? .mov : .mp4
let videoOnly = outURL.deletingPathExtension().appendingPathExtension(fileType == .mov ? "video.mov" : "video.mp4")
try? FileManager.default.removeItem(at: videoOnly)
let writer = try AVAssetWriter(outputURL: videoOnly, fileType: fileType)
let settings: [String: Any] = [
  AVVideoCodecKey: AVVideoCodecType.h264,
  AVVideoWidthKey: W, AVVideoHeightKey: H,
  AVVideoCompressionPropertiesKey: [
    AVVideoAverageBitRateKey: Int(ProcessInfo.processInfo.environment["BITRATE"] ?? "") ?? (W >= 3000 ? 60_000_000 : 24_000_000),
    AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
    AVVideoMaxKeyFrameIntervalKey: Int(fps) * 2,
    AVVideoExpectedSourceFrameRateKey: Int(fps),
  ],
  AVVideoColorPropertiesKey: [
    AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
    AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
    AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2,
  ],
]
let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
input.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H,
])
writer.add(input)
writer.startWriting()
writer.startSession(atSourceTime: .zero)

let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)!
import ImageIO
// One frame, decoded and fitted to W x H. A JPEG twice the output size is decoded straight at half size by
// its own decoder (much faster than decoding the full image and scaling it); anything else is drawn scaled.
func frameBuffer(_ name: String) -> CVPixelBuffer? {
  autoreleasepool {
    let url = dir.appendingPathComponent(name) as CFURL
    guard let src = CGImageSourceCreateWithURL(url, nil) else { return nil }
    let opts: [CFString: Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceThumbnailMaxPixelSize: max(W, H),
                                 kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceShouldCacheImmediately: true]
    guard let cg = CGImageSourceCreateThumbnailAtIndex(src, 0, opts as CFDictionary) else { return nil }
    var pb: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
    guard let buf = pb else { return nil }
    CVPixelBufferLockBaseAddress(buf, [])
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buf), width: W, height: H, bitsPerComponent: 8,
                        bytesPerRow: CVPixelBufferGetBytesPerRow(buf), space: colorSpace,
                        bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: W, height: H))
    CVPixelBufferUnlockBaseAddress(buf, [])
    return buf
  }
}
// Frames are decoded on every core at once, a batch at a time, and handed to the encoder in order.
let BATCH = Int(env["ENC_BATCH"] ?? "") ?? 24
var i0 = 0
let lock = NSLock()
while i0 < files.count {
  let n = min(BATCH, files.count - i0)
  var bufs = [CVPixelBuffer?](repeating: nil, count: n)
  DispatchQueue.concurrentPerform(iterations: n) { k in
    let b = frameBuffer(files[i0 + k])
    lock.lock(); bufs[k] = b; lock.unlock()
  }
  for k in 0..<n {
    guard let buf = bufs[k] else { print("frame \(i0 + k) unreadable"); continue }
    while !input.isReadyForMoreMediaData { usleep(1000) }
    adaptor.append(buf, withPresentationTime: CMTime(value: CMTimeValue(i0 + k), timescale: fps))
  }
  i0 += n
  if i0 % 600 < BATCH { print("frame \(i0)/\(files.count)"); fflush(stdout) }
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
guard writer.status == .completed else { print("video failed: \(String(describing: writer.error))"); exit(1) }

// Add the soundtrack.
try? FileManager.default.removeItem(at: outURL)
guard let audioPath else { try FileManager.default.moveItem(at: videoOnly, to: outURL); print("wrote \(outURL.path)"); exit(0) }
let comp = AVMutableComposition()
let vAsset = AVURLAsset(url: videoOnly)
let aAsset = AVURLAsset(url: URL(fileURLWithPath: audioPath))
let sem = DispatchSemaphore(value: 0)
Task {
  do {
    let vTrack = try await vAsset.loadTracks(withMediaType: .video)[0]
    let aTrack = try await aAsset.loadTracks(withMediaType: .audio)[0]
    let vDur = try await vAsset.load(.duration)
    let cv = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
    try cv.insertTimeRange(CMTimeRange(start: .zero, duration: vDur), of: vTrack, at: .zero)
    let ca = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
    let aDur = try await aAsset.load(.duration)
    try ca.insertTimeRange(CMTimeRange(start: .zero, duration: CMTimeMinimum(aDur, vDur)), of: aTrack, at: .zero)
    let exp = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetPassthrough)!
    try await exp.export(to: outURL, as: fileType)
    print("wrote \(outURL.path)")
  } catch { print("mux failed: \(error)") }
  sem.signal()
}
sem.wait()
try? FileManager.default.removeItem(at: videoOnly)
