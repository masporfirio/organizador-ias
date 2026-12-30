// Append to Desktop.swift in a temporary directory, then compile with -D UI_TEST.
// Draw the actual controls offscreen. No installer, LaunchAgent or real workspace.
let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let source = URL(fileURLWithPath: CommandLine.arguments[1])
let output = URL(fileURLWithPath: CommandLine.arguments[2])
if let icon = NSImage(contentsOf: output.appendingPathComponent("Organizer.icns")) {
    app.applicationIconImage = icon
}
precondition(Language.preferred(nil, ["pt-PT"]) == "pt-BR")
precondition(Language.preferred(nil, ["de-AT"]) == "de")
precondition(Language.preferred(nil, ["es-MX"]) == "en")
precondition(Language.preferred("en", ["de"]) == "en")

let names = "Antigravity, ChatGPT, Claude, Claude-Code, Codex, Gemini"
let setup = State(defaults: names, tools: nil, status: nil, error: nil, scheduled: nil,
                  native: nil, counts: nil, total: nil)
func sample(_ outcome: String, _ scheduled: Bool, _ files: Int?) -> State {
    let counts = ["copias_novas": 6, "copias_recuperadas": 0, "versoes_numeradas": 0,
                  "conflitos_pendentes": 0, "atalhos_novos": 0]
    return State(defaults: nil, tools: names,
                 status: outcome.isEmpty ? "" : "2026-12-30T22:30:26 " + outcome,
                 error: nil, scheduled: scheduled, native: false,
                 counts: outcome.isEmpty ? [:] : counts, total: files)
}
let window = NSWindow(contentRect: .zero, styleMask: [.titled, .closable],
                      backing: .buffered, defer: false)
window.titlebarAppearsTransparent = true
window.isReleasedWhenClosed = false
for code in Language.codes {
    let language = Language(code, resources: source)
    for (name, state) in [("setup", setup), ("ready", sample("", false, 0)),
                          ("results", sample("OK", false, 6)),
                          ("scheduled", sample("OK", true, 123456789)),
                          ("partial", sample("Partial", false, nil)),
                          ("failed", sample("Failed", false, nil))] {
        let p = Panel(state, language)
        window.setContentSize(p.frame.size)
        window.contentView = p
        window.appearance = NSAppearance(named: name == "setup" ? .aqua : .darkAqua)
        window.displayIfNeeded()
        p.layoutSubtreeIfNeeded()
        let controls = p.subviews.compactMap { $0 as? NSButton }
        let ids = Set(controls.compactMap { $0.identifier?.rawValue })
        var pressed = [String]()
        p.action = { pressed.append($0) }
        for item in controls where item.identifier != nil {
            if let action = item.action { _ = item.sendAction(action, to: item.target) }
        }
        precondition(Set(pressed) == ids)
        precondition(p.picker.sendAction(p.picker.action!, to: p.picker.target))
        precondition(pressed.last == "language")
        if name == "setup" {
            precondition(!p.field.stringValue.isEmpty && p.extra.state == .off)
            precondition(ids.contains("setup") && ids.contains("cancel"))
        } else {
            precondition(ids.contains("run") && ids.contains("done"))
            precondition(ids.contains("enable") == (name == "results"))
            precondition(ids.contains("disable") == (name == "scheduled"))
        }
        precondition(p.picker.titleOfSelectedItem == Language.titles[Language.codes.firstIndex(of: code)!])
        for item in p.subviews {
            precondition(p.bounds.contains(item.frame))
            if let label = item as? NSTextField, !label.isEditable {
                let size = label.cell!.cellSize(forBounds: NSRect(x:0,y:0,width:label.frame.width,height:500))
                precondition(size.height <= label.frame.height + 1, "Height: \(code) \(label.stringValue) \(size)")
                if label.usesSingleLineMode {
                    precondition(label.intrinsicContentSize.width <= label.frame.width + 1,
                                 "Width: \(code) \(label.stringValue)")
                }
            }
        }
        for button in controls {
            precondition(button.intrinsicContentSize.width <= button.frame.width + 2,
                         "Button: \(code) \(button.title) \(button.intrinsicContentSize)")
        }
        let rep = p.bitmapImageRepForCachingDisplay(in: p.bounds)!
        p.cacheDisplay(in: p.bounds, to: rep)
        try rep.representation(using: .png, properties: [:])!.write(
            to: output.appendingPathComponent("\(code)-\(name).png"))
        print(code, name, "OK")
    }
}
