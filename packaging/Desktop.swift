import AppKit

struct State: Decodable {
    let defaults, tools, status, error: String?
    let scheduled, native: Bool?
    let counts: [String: Int]?
    let total: Int?
}

struct Failure: Error { let key: String }

func engine(_ args: [String]) throws -> State {
    let task = Process(), pipe = Pipe()
    task.executableURL = Bundle.main.bundleURL.appendingPathComponent("Contents/MacOS/Engine")
    task.arguments = args
    task.standardOutput = pipe
    try task.run()
    let data = pipe.fileHandleForReading.readDataToEndOfFile()
    task.waitUntilExit()
    let state = try JSONDecoder().decode(State.self, from: data)
    guard task.terminationStatus == 0 && state.error == nil else {
        throw Failure(key: state.error ?? "generic")
    }
    return state
}

struct Language {
    static let codes = ["en", "pt-BR", "de"]
    static let titles = ["English", "Português (Brasil)", "Deutsch"]
    static let preference = "OrganizerLanguage"
    static func preferred(_ saved: String?, _ languages: [String]) -> String {
        if let saved = saved, codes.contains(saved) { return saved }
        for item in languages {
            let code = item.prefix(while: { $0 != "-" && $0 != "_" })
            if code == "pt" { return "pt-BR" }
            if codes.contains(String(code)) { return String(code) }
        }
        return "en"
    }

    let code: String
    let bundle: Bundle
    init(_ code: String, resources: URL = Bundle.main.resourceURL!) {
        self.code = code
        bundle = Bundle(url: resources.appendingPathComponent(code + ".lproj")) ?? Bundle.main
    }
    func text(_ key: String) -> String {
        bundle.localizedString(forKey: key, value: nil, table: nil)
    }
    func date(_ stamp: String) -> String {
        let parser = DateFormatter()
        parser.locale = Locale(identifier: "en_US_POSIX")
        parser.timeZone = TimeZone(secondsFromGMT: 0)
        parser.dateFormat = "yyyy-MM-dd'T'HH:mm:ss"
        guard let value = parser.date(from: stamp) else { return stamp }
        let display = DateFormatter()
        display.locale = Locale(identifier: code)
        display.timeZone = parser.timeZone
        display.dateStyle = .medium
        display.timeStyle = .medium
        return display.string(from: value)
    }
}

// One native window for setup and results. The value column never wraps.
final class Panel: NSView {
    override var isFlipped: Bool { true }

    override func draw(_ dirtyRect: NSRect) {
        NSColor.windowBackgroundColor.setFill()
        dirtyRect.fill()
    }
    let language: Language
    let field = NSTextField()
    let extra = NSButton()
    let picker = NSPopUpButton()
    var action: ((String) -> Void)?
    static let metrics = [
        ("copias_novas", "doc.on.doc"), ("copias_recuperadas", "arrow.uturn.backward"),
        ("versoes_numeradas", "number"), ("conflitos_pendentes", "exclamationmark.triangle"),
        ("atalhos_novos", "link")
    ]

    init(_ state: State, _ language: Language) {
        self.language = language
        super.init(frame: NSRect(x: 0, y: 0, width: 552, height: state.defaults == nil ? 532 : 324))
        let icon = NSImageView(frame: rect(18, 4, 56, 56))
        icon.image = Bundle.main.image(forResource: "Organizer") ?? NSApp.applicationIconImage
        addSubview(icon)
        label("Organizador IAs", rect(82, 9, 250, 25), 19, .semibold)
        label("~/Documents/IAs", rect(82, 35, 250, 18), 12, .regular, .secondaryLabelColor)
        picker.addItems(withTitles: Language.titles)
        picker.selectItem(at: Language.codes.firstIndex(of: language.code) ?? 0)
        picker.frame = rect(352, 19, 178, 26)
        picker.setAccessibilityLabel(language.text("language"))
        picker.target = self
        picker.action = #selector(changeLanguage)
        addSubview(picker)
        if let defaults = state.defaults {
            setup(defaults)
        } else {
            dashboard(state)
        }
    }

    required init?(coder: NSCoder) { fatalError("Programmatic interface") }

    private func rect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) -> NSRect {
        NSRect(x: x, y: y, width: w, height: h)
    }

    @discardableResult
    private func label(_ text: String, _ frame: NSRect, _ size: CGFloat = 13,
                       _ weight: NSFont.Weight = .regular, _ color: NSColor = .labelColor,
                       lines: Int = 1) -> NSTextField {
        let view = NSTextField(labelWithString: text)
        view.frame = frame
        view.font = .systemFont(ofSize: size, weight: weight)
        view.textColor = color
        view.maximumNumberOfLines = lines
        view.usesSingleLineMode = lines == 1
        view.lineBreakMode = lines == 1 ? .byTruncatingTail : .byWordWrapping
        addSubview(view)
        return view
    }

    private func value(_ number: String, _ frame: NSRect, _ size: CGFloat,
                       _ color: NSColor = .labelColor) {
        let view = label(number, frame)
        view.alignment = .right
        view.textColor = color
        var fontSize = size
        repeat {
            view.font = .monospacedDigitSystemFont(ofSize: fontSize, weight: .semibold)
            fontSize -= 1
        } while view.intrinsicContentSize.width > frame.width && fontSize >= 11
    }

    private func line(_ y: CGFloat) {
        let separator = NSBox(frame: rect(24, y, 504, 1))
        separator.boxType = .separator
        addSubview(separator)
    }

    private func button(_ key: String, _ frame: NSRect, shortcut: String = "") {
        let control = NSButton(title: language.text(key), target: self, action: #selector(press(_:)))
        control.identifier = NSUserInterfaceItemIdentifier(key)
        control.bezelStyle = .rounded
        control.controlSize = .large
        control.frame = frame
        control.keyEquivalent = shortcut
        if key == "run" || key == "setup" { control.bezelColor = .controlAccentColor }
        addSubview(control)
    }

    @objc private func press(_ sender: NSButton) {
        if let key = sender.identifier?.rawValue { action?(key) }
    }
    @objc private func changeLanguage() { action?("language") }

    private func setup(_ defaults: String) {
        let t = language.text
        label(t("tools"), rect(24, 80, 504, 20), 14, .semibold)
        field.frame = rect(24, 106, 504, 28)
        field.stringValue = defaults
        field.setAccessibilityLabel(t("tools"))
        field.isBezeled = true
        field.bezelStyle = .roundedBezel
        field.controlSize = .large
        field.usesSingleLineMode = true
        field.cell?.isScrollable = true
        addSubview(field)
        label(t("intro"), rect(24, 140, 504, 33), 12, .regular, .secondaryLabelColor, lines: 2)
        extra.setButtonType(.switch)
        extra.title = t("native")
        extra.state = .off
        extra.frame = rect(23, 178, 506, 22)
        addSubview(extra)
        label(t("help"), rect(24, 208, 504, 50), 12, .regular, .secondaryLabelColor, lines: 3)
        line(259)
        button("cancel", rect(238, 273, 144, 36), shortcut: "\u{1b}")
        button("setup", rect(384, 273, 148, 36), shortcut: "\r")
    }

    private func dashboard(_ state: State) {
        let t = language.text
        let tools = state.tools ?? ""
        label(tools, rect(24, 68, 504, 20), 13).toolTip = tools
        let card = NSBox(frame: rect(24, 96, 504, 76))
        card.boxType = .custom
        card.borderWidth = 0
        card.cornerRadius = 12
        card.fillColor = NSColor.systemTeal.withAlphaComponent(0.13)
        addSubview(card)
        label(t("total"), rect(40, 111, 313, 24), 16, .semibold)
        label(t(state.total == nil ? "unavailable" : "explain"), rect(40, 138, 340, 32),
              12, .regular, .secondaryLabelColor, lines: 2)
        value(state.total.map(String.init) ?? "—", rect(384, 112, 128, 48), 34)

        let parts = (state.status ?? "").split(separator: " ").map(String.init)
        let result = parts.last ?? ""
        label(t("last"), rect(24, 191, 170, 20), 14, .semibold)
        let when = parts.count == 2 ? language.date(parts[0]) : ""
        let outcome = result == "OK" ? "OK" : t(result == "Partial" ? "Partial" : "Failed")
        let detail = result.isEmpty ? t("ready") : when + "  ·  " + outcome
        label(detail, rect(194, 192, 334, 20), 12, .medium,
              result.isEmpty || result == "OK" ? .secondaryLabelColor : .systemOrange).alignment = .right

        for (i, metric) in Self.metrics.enumerated() {
            let (key, symbol) = metric
            let y = CGFloat(224 + 33 * i)
            let image = NSImageView(frame: rect(26, y, 18, 18))
            image.image = NSImage(systemSymbolName: symbol, accessibilityDescription: nil)
            image.contentTintColor = .secondaryLabelColor
            addSubview(image)
            label(t(key), rect(54, y, 310, 22))
            let count = state.counts?[key]
            let warning = key == "conflitos_pendentes" && (count ?? 0) > 0
            let number = result == "Failed" ? nil : count
            value(number.map(String.init) ?? "—", rect(368, y - 1, 160, 23), 14,
                  warning ? .systemOrange : .labelColor)
            line(y + 26)
        }
        let scheduled = state.scheduled == true
        label(t(scheduled ? "on" : "off"), rect(24, 408, 275, 24), 13, .medium)
        if scheduled || result == "OK" {
            button(scheduled ? "disable" : "enable", rect(304, 398, 228, 36))
        }
        line(454)
        button("done", rect(200, 476, 136, 36), shortcut: "\r")
        button("run", rect(340, 476, 192, 36))
    }
}

final class Organizer: NSObject, NSWindowDelegate {
    private let window = NSWindow(contentRect: .zero, styleMask: [.titled, .closable],
                                  backing: .buffered, defer: false)
    private var language = Language(Language.preferred(
        UserDefaults.standard.string(forKey: Language.preference), Locale.preferredLanguages))
    private var state: State?

    func start() {
        window.title = "Organizador IAs"
        window.titleVisibility = .hidden
        window.titlebarAppearsTransparent = true
        window.isReleasedWhenClosed = false
        window.delegate = self
        perform(["status"])
        guard state != nil else { return }
        window.center()
        window.makeKeyAndOrderFront(nil)
        NSApp.runModal(for: window)
    }

    func windowShouldClose(_ sender: NSWindow) -> Bool {
        NSApp.stopModal()
        return true
    }

    private func perform(_ arguments: [String]) {
        do {
            state = try engine(arguments)
            redraw()
        } catch {
            let alert = NSAlert()
            alert.messageText = "Organizador IAs"
            alert.informativeText = language.text((error as? Failure)?.key ?? "generic")
            alert.addButton(withTitle: language.text("close"))
            alert.runModal()
        }
    }

    private func redraw() {
        guard let state = state else { return }
        let panel = Panel(state, language)
        panel.action = { [weak self, weak panel] key in
            guard let self = self, let panel = panel else { return }
            switch key {
            case "done", "cancel": self.window.performClose(nil)
            case "language":
                let code = Language.codes[panel.picker.indexOfSelectedItem]
                self.language = Language(code)
                UserDefaults.standard.set(code, forKey: Language.preference)
                self.redraw()
            case "setup":
                self.perform(["setup", panel.extra.state == .on ? "yes" : "no", panel.field.stringValue])
            default: self.perform([key])
            }
        }
        if state.defaults != nil, let old = window.contentView as? Panel {
            panel.field.stringValue = old.field.stringValue
            panel.extra.state = old.extra.state
        }
        let center = NSPoint(x: window.frame.midX, y: window.frame.midY)
        window.setContentSize(panel.frame.size)
        window.contentView = panel
        if window.isVisible {
            window.setFrameOrigin(NSPoint(x: center.x - window.frame.width / 2,
                                          y: center.y - window.frame.height / 2))
            window.setFrame(window.constrainFrameRect(window.frame, to: nil), display: true)
        }
        window.makeFirstResponder(state.defaults == nil ? nil : panel.field)
    }
}

#if !UI_TEST
if CommandLine.arguments.dropFirst().first == "--background" {
    do { _ = try engine(["background"]) } catch { exit(1) }
} else {
    let app = NSApplication.shared
    app.setActivationPolicy(.accessory)
    app.activate(ignoringOtherApps: true)
    let organizer = Organizer()
    organizer.start()
}
#endif
