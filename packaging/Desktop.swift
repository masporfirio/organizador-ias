import AppKit

struct State: Decodable {
    let defaults, tools, status, error: String?
    let scheduled, native: Bool?
    let counts: [String: Int]?

}

func engine(_ args: [String]) throws -> State {
    let task = Process(), pipe = Pipe()
    task.executableURL = Bundle.main.bundleURL.appendingPathComponent("Contents/MacOS/Engine")
    task.arguments = args
    task.standardOutput = pipe
    try task.run()
    let data = pipe.fileHandleForReading.readDataToEndOfFile()
    task.waitUntilExit()
    let state = try JSONDecoder().decode(State.self, from: data)
    if task.terminationStatus != 0 || state.error != nil {
        throw NSError(domain: "Organizer", code: 1, userInfo: [
            NSLocalizedDescriptionKey: state.error ?? "Could not finish the operation."
        ])
    }
    return state
}

func dialog(_ title: String, _ details: String, _ buttons: [String]) -> NSAlert {
    let alert = NSAlert()
    alert.messageText = title
    alert.informativeText = details
    for label in buttons { alert.addButton(withTitle: label) }
    return alert
}

func present() throws {
    let app = NSApplication.shared
    app.setActivationPolicy(.accessory)
    app.activate(ignoringOtherApps: true)
    var state = try engine(["status"])
    if let defaults = state.defaults {
        let alert = dialog("Set up Organizador IAs",
            "Enter one or more AI names separated by commas. Use letters A–Z, digits and hyphens. Setup creates folders in ~/Documents/IAs. Run Now copies matching downloads and keeps the originals.",
            ["Set Up", "Cancel"])
        let field = NSTextField(string: defaults)
        field.frame = NSRect(x: 0, y: 40, width: 400, height: 24)
        let native = NSButton(checkboxWithTitle: "Include project links and Codex or Claude output copies", target: nil, action: nil)
        native.frame = NSRect(x: 0, y: 6, width: 400, height: 24)
        let view = NSView(frame: NSRect(x: 0, y: 0, width: 400, height: 70))
        view.addSubview(field)
        view.addSubview(native)
        alert.accessoryView = view
        alert.window.initialFirstResponder = field
        guard alert.runModal() == .alertFirstButtonReturn else { return }
        state = try engine(["setup", native.state == .on ? "yes" : "no", field.stringValue])
    }
    while true {
        let scheduled = state.scheduled == true
        let stats = state.counts ?? [:]
        let last = state.status ?? ""
        let results = last.isEmpty ? "Ready for the first manual run." :
            "Last run: \(last)\nNew copies: \(stats["copias_novas"] ?? 0)    Recovered: \(stats["copias_recuperadas"] ?? 0)\nNumbered versions: \(stats["versoes_numeradas"] ?? 0)    Conflicts: \(stats["conflitos_pendentes"] ?? 0)    Links: \(stats["atalhos_novos"] ?? 0)"
        let details = "\(state.tools ?? "")\n~/Documents/IAs\n\n\(results)\n\nSchedule: \(scheduled ? "at login and every 5 minutes" : "off")"
        var buttons = ["Run Now", "Done"]
        if scheduled || last.hasSuffix(" OK") {
            buttons.append(scheduled ? "Disable Schedule" : "Enable Schedule")
        }
        let alert = dialog("Organizador IAs", details, buttons)
        alert.buttons[0].keyEquivalent = ""
        alert.buttons[1].keyEquivalent = "\r"
        switch alert.runModal() {
        case .alertFirstButtonReturn: state = try engine(["run"])
        case .alertThirdButtonReturn: state = try engine([scheduled ? "disable" : "enable"])
        default: return
        }
    }
}

if CommandLine.arguments.dropFirst().first == "--background" {
    do { _ = try engine(["run"]) } catch { exit(1) }
} else {
    do { try present() } catch {
        _ = dialog("Organizador IAs", error.localizedDescription, ["Close"]).runModal()
    }
}
