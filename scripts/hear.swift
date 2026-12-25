// Copyright (c) 2026 Seif Hashish. MIT License.
// hear <clip.wav> [locale, default en-US]
// Writes what a listener would hear in a clip as JSON: {"text": "...", "words": [["word", start, end], ...]}.
// Uses the speech recognition built into macOS 26 and later, on this computer; nothing is sent anywhere.
// Exits 2 when the language is not on this computer yet (System Settings, Keyboard, Dictation adds it).
import AVFoundation
import Foundation
import Speech

let args = CommandLine.arguments
guard args.count >= 2 else { print("usage: hear clip.wav [locale]"); exit(1) }

@available(macOS 26.0, *)
func hear(_ path: String, _ want: Locale) async throws {
  guard let locale = await SpeechTranscriber.supportedLocale(equivalentTo: want) else { FileHandle.standardError.write(Data("this language is not supported\n".utf8)); exit(2) }
  let have = await SpeechTranscriber.installedLocales.map { $0.identifier(.bcp47) }
  guard have.contains(locale.identifier(.bcp47)) else { FileHandle.standardError.write(Data("not on this computer yet: \(locale.identifier(.bcp47)); have \(have)\n".utf8)); exit(2) }
  let t = SpeechTranscriber(locale: locale, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
  let analyzer = SpeechAnalyzer(modules: [t])
  let file = try AVAudioFile(forReading: URL(fileURLWithPath: path))
  let collect = Task { () -> (String, [[Any]]) in
    var text = "", words: [[Any]] = []
    for try await r in t.results {
      text += String(r.text.characters)
      for run in r.text.runs {
        let w = String(r.text[run.range].characters).trimmingCharacters(in: .whitespacesAndNewlines)
        if let a = run.audioTimeRange, !w.isEmpty { words.append([w, NSDecimalNumber(string: String(format: "%.3f", a.start.seconds)), NSDecimalNumber(string: String(format: "%.3f", a.end.seconds))]) }
      }
    }
    return (text, words)
  }
  if let last = try await analyzer.analyzeSequence(from: file) { try await analyzer.finalizeAndFinish(through: last) } else { await analyzer.cancelAndFinishNow() }
  let (text, words) = try await collect.value
  let out = try JSONSerialization.data(withJSONObject: ["text": text.trimmingCharacters(in: .whitespacesAndNewlines), "words": words], options: [.sortedKeys])
  print(String(data: out, encoding: .utf8)!)
}

if #available(macOS 26.0, *) {
  do { try await hear(args[1], Locale(identifier: args.count > 2 ? args[2] : "en-US")) }
  catch { FileHandle.standardError.write(Data("could not hear it: \(error)\n".utf8)); exit(1) }
} else { FileHandle.standardError.write(Data("needs macOS 26 or later\n".utf8)); exit(2) }
