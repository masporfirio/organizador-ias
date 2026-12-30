// Render a folder with a four-point star at every macOS icon size.
import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
func color(_ hex: Int) -> NSColor {
    return NSColor(srgbRed: CGFloat((hex >> 16) & 255) / 255,
                   green: CGFloat((hex >> 8) & 255) / 255,
                   blue: CGFloat(hex & 255) / 255, alpha: 1)
}

func rounded(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ r: CGFloat) -> NSBezierPath {
    return NSBezierPath(roundedRect: NSRect(x:x, y:y, width:w, height:h), xRadius:r, yRadius:r)
}

for size in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let n = size * scale
        let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        let context = NSGraphicsContext(bitmapImageRep: bitmap)!
        NSGraphicsContext.current = context
        context.cgContext.scaleBy(x: CGFloat(n) / 1024, y: CGFloat(n) / 1024)
        let tile = rounded(100, 100, 824, 824, 185)
        NSGradient(starting: color(0x102343), ending: color(0x31588B))!.draw(in: tile, angle: 62)
        color(0x18BDAE).setFill()
        rounded(211, 300, 602, 365, 50).fill()
        rounded(211, 558, 272, 171, 53).fill()
        color(0xF5FFFA).setFill()
        rounded(251, 404, 522, 224, 29).fill()
        let front = rounded(211, 299, 602, 278, 51)
        NSGradient(starting: color(0x18BFB2), ending: color(0x86F8DE))!.draw(in: front, angle: 90)
        let star = NSBezierPath()
        star.move(to: NSPoint(x:512,y:547))
        for (x,y) in [(621,438), (512,329), (403,438), (512,547)] {
            let center = NSPoint(x:512, y:438)
            let start = star.currentPoint
            star.curve(to: NSPoint(x:x,y:y),
                       controlPoint1: NSPoint(x: center.x + 0.32*(start.x-center.x),
                                              y: center.y + 0.32*(start.y-center.y)),
                       controlPoint2: NSPoint(x: center.x + 0.32*(CGFloat(x)-center.x),
                                              y: center.y + 0.32*(CGFloat(y)-center.y)))
        }
        color(0x103554).setFill()
        star.fill()
        NSGraphicsContext.restoreGraphicsState()
        let name = "icon_\(size)x\(size)" + (scale == 2 ? "@2x" : "") + ".png"
        try bitmap.representation(using: .png, properties: [:])!.write(to: folder.appendingPathComponent(name))
    }
}
