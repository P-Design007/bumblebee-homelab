import SwiftUI
import os
import UIKit
import LocalLLMClient
import LocalLLMClientLlama

struct ModelPreset: Identifiable, Hashable {
    let id: String
    let name: String
    let repo: String
    let file: String
    let sizeMB: Int
}

let presets: [ModelPreset] = [
    ModelPreset(id: "llama32-1b", name: "Llama 3.2 1B", repo: "bartowski/Llama-3.2-1B-Instruct-GGUF", file: "Llama-3.2-1B-Instruct-Q4_K_M.gguf", sizeMB: 770),
    ModelPreset(id: "qwen-coder-1.5b", name: "Qwen2.5 Coder 1.5B", repo: "bartowski/Qwen2.5-Coder-1.5B-Instruct-GGUF", file: "Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.gguf", sizeMB: 940),
    ModelPreset(id: "smollm2-1.7b", name: "SmolLM2 1.7B", repo: "bartowski/SmolLM2-1.7B-Instruct-GGUF", file: "SmolLM2-1.7B-Instruct-Q4_K_M.gguf", sizeMB: 1011),
    ModelPreset(id: "llama32-3b", name: "Llama 3.2 3B (ausreizen)", repo: "bartowski/Llama-3.2-3B-Instruct-GGUF", file: "Llama-3.2-3B-Instruct-Q4_K_M.gguf", sizeMB: 1926),
    ModelPreset(id: "phi4mini", name: "Phi-4 mini 3.8B (ausreizen)", repo: "unsloth/Phi-4-mini-instruct-GGUF", file: "Phi-4-mini-instruct-Q4_K_M.gguf", sizeMB: 2376)
]

enum Mem {
    static func availableMB() -> Int {
        Int(os_proc_available_memory() / 1_048_576)
    }

    static func footprintMB() -> Int {
        var info = task_vm_info_data_t()
        var count = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<integer_t>.size)
        let kr = withUnsafeMutablePointer(to: &info) { ptr in
            ptr.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { raw in
                task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), raw, &count)
            }
        }
        return kr == KERN_SUCCESS ? Int(info.phys_footprint / 1_048_576) : 0
    }

    static func planContext(sizeMB: Int) -> Int {
        let budget = Double(max(0, availableMB() - 300)) * 0.5
        let perToken = sizeMB > 1500 ? 0.12 : 0.05
        let fit = Int(budget / perToken)
        for c in [8192, 4096, 2048, 1024] where c <= fit { return c }
        return 512
    }
}

let systemPrompt = "Du bist Bumblebee, ein hilfreicher Assistent auf einem iPhone. Antworte immer auf Deutsch, kurz und klar. Bei Code nutze Codeblöcke."

@Observable @MainActor
final class Chat {
    struct Line: Identifiable {
        let id = UUID()
        var isUser: Bool
        var text: String
    }

    var lines: [Line] = []
    var status = "Kein Modell geladen"
    var progress = 0.0
    var isLoading = false
    var isGenerating = false
    var ready = false
    var ctx = 0
    var availableMB = 0
    var footprintMB = 0
    private var session: LLMSession?

    init() {
        NotificationCenter.default.addObserver(forName: UIApplication.didReceiveMemoryWarningNotification, object: nil, queue: .main) { [weak self] _ in
            Task { @MainActor in self?.status = "Speicherwarnung von iOS" }
        }
    }

    func refreshMemory() {
        availableMB = Mem.availableMB()
        footprintMB = Mem.footprintMB()
    }

    func load(repo: String, file: String, sizeMB: Int) async {
        guard !isLoading else { return }
        isLoading = true
        ready = false
        session = nil
        progress = 0
        UIApplication.shared.isIdleTimerDisabled = true
        defer {
            isLoading = false
            UIApplication.shared.isIdleTimerDisabled = false
        }
        refreshMemory()
        let plan = Mem.planContext(sizeMB: sizeMB)
        ctx = plan
        status = "Lade \(file) · Kontext \(plan)"
        let model = LLMSession.DownloadModel.llama(
            id: repo,
            model: file,
            parameter: .init(context: plan, numberOfThreads: 2, batch: 256, temperature: 0.4)
        )
        do {
            try await model.downloadModel { @MainActor [weak self] value in
                self?.progress = value
            }
            var s = LLMSession(model: model)
            s.messages = [.system(systemPrompt)]
            session = s
            ready = true
            status = "Bereit · \(file) · Kontext \(plan)"
        } catch {
            status = "Fehler: \(error.localizedDescription)"
        }
        refreshMemory()
    }

    func send(_ text: String) async {
        guard let session, !isGenerating, !text.isEmpty else { return }
        isGenerating = true
        UIApplication.shared.isIdleTimerDisabled = true
        defer {
            isGenerating = false
            UIApplication.shared.isIdleTimerDisabled = false
        }
        lines.append(Line(isUser: true, text: text))
        lines.append(Line(isUser: false, text: ""))
        let index = lines.count - 1
        do {
            for try await chunk in session.streamResponse(to: text) {
                lines[index].text += chunk
            }
        } catch {
            lines[index].text += "\n[Fehler: \(error.localizedDescription)]"
        }
        refreshMemory()
    }

    func reset() {
        lines = []
        session?.messages = [.system(systemPrompt)]
    }
}

struct ContentView: View {
    @State private var chat = Chat()
    @State private var selection = presets[0]
    @State private var customRepo = ""
    @State private var customFile = ""
    @State private var input = ""
    private let timer = Timer.publish(every: 1, on: .main, in: .common).autoconnect()

    private var memoryColor: Color {
        let total = Double(chat.footprintMB + chat.availableMB)
        guard total > 0 else { return .gray }
        let ratio = Double(chat.footprintMB) / total
        return ratio < 0.6 ? .green : (ratio < 0.85 ? .orange : .red)
    }

    var body: some View {
        VStack(spacing: 8) {
            Text("RAM belegt \(chat.footprintMB) MB · frei \(chat.availableMB) MB · Kontext \(chat.ctx)")
                .font(.system(size: 12, design: .monospaced))
                .foregroundStyle(memoryColor)
            Picker("Modell", selection: $selection) {
                ForEach(presets) { preset in
                    Text(preset.name).tag(preset)
                }
            }
            .pickerStyle(.menu)
            DisclosureGroup("Eigenes Modell") {
                TextField("Hugging-Face-Repo, z. B. nutzer/Name-GGUF", text: $customRepo)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                TextField("Dateiname (.gguf)", text: $customFile)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
            }
            HStack {
                Button(chat.isLoading ? "Lädt …" : "Modell laden") {
                    let useCustom = !customRepo.isEmpty && !customFile.isEmpty
                    let repo = useCustom ? customRepo : selection.repo
                    let file = useCustom ? customFile : selection.file
                    let size = useCustom ? 2000 : selection.sizeMB
                    Task { await chat.load(repo: repo, file: file, sizeMB: size) }
                }
                .disabled(chat.isLoading)
                Button("Neu") { chat.reset() }
            }
            if chat.isLoading {
                ProgressView(value: chat.progress)
            }
            Text(chat.status)
                .font(.caption)
                .foregroundStyle(.secondary)
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 8) {
                    ForEach(chat.lines) { line in
                        Text(line.text)
                            .frame(maxWidth: .infinity, alignment: line.isUser ? .trailing : .leading)
                            .foregroundStyle(line.isUser ? Color.orange : Color.primary)
                            .textSelection(.enabled)
                    }
                }
            }
            HStack {
                TextField("Nachricht", text: $input, axis: .vertical)
                    .textFieldStyle(.roundedBorder)
                Button("Senden") {
                    let text = input
                    input = ""
                    Task { await chat.send(text) }
                }
                .disabled(!chat.ready || chat.isGenerating)
            }
        }
        .padding()
        .onReceive(timer) { _ in chat.refreshMemory() }
    }
}

@main
struct BumblebeeApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}
