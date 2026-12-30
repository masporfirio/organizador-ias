import Foundation

// Run one local cycle. The per-user LaunchAgent handles the optional schedule.
guard let script = Bundle.main.url(forResource: "organizar", withExtension: "py") else {
    exit(2)
}
let process = Process()
process.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
process.arguments = ["-I", "-B", script.path]
do {
    try process.run()
    process.waitUntilExit()
    exit(process.terminationStatus)
} catch {
    FileHandle.standardError.write(Data("Could not start the local Python runtime.\n".utf8))
    exit(1)
}
