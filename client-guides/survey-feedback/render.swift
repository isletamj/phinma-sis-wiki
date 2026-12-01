// Renders an HTML file of fixed 8.5x11in <section class="page"> sheets to a PDF
// using WebKit printing. Usage: swift render.swift in.html out.pdf
import AppKit
import WebKit

let args = CommandLine.arguments
let inURL = URL(fileURLWithPath: args[1])
let outURL = URL(fileURLWithPath: args[2])

final class Renderer: NSObject, WKNavigationDelegate {
    let web: WKWebView
    let window: NSWindow
    init(frame: NSRect) {
        let cfg = WKWebViewConfiguration()
        web = WKWebView(frame: frame, configuration: cfg)
        window = NSWindow(contentRect: frame, styleMask: [.borderless], backing: .buffered, defer: false)
        super.init()
        window.contentView = web
        web.navigationDelegate = self
    }
    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        // give fonts/layout a moment
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.8) { self.check() }
    }
    func check() {
        let js = """
        (() => { const out = [];
          document.querySelectorAll('section.page').forEach((s, i) => {
            const c = s.querySelector('.content'); if (!c) return;
            const foot = s.querySelector('.runfoot');
            const limit = foot ? foot.getBoundingClientRect().top - 6 : s.getBoundingClientRect().bottom - 20;
            let maxBottom = 0;
            c.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height > 0) maxBottom = Math.max(maxBottom, r.bottom); });
            const over = Math.round(maxBottom - limit);
            out.push((i+1) + ':' + over);
          });
          return out.join(' '); })()
        """
        web.evaluateJavaScript(js) { result, error in
            print("overflow(px, >0 means overflow):", result ?? error ?? "nil")
            self.printPDF()
        }
    }
    func printPDF() {
        let info = NSPrintInfo.shared.copy() as! NSPrintInfo
        info.paperSize = NSSize(width: 612, height: 792)
        info.topMargin = 0; info.bottomMargin = 0; info.leftMargin = 0; info.rightMargin = 0
        info.horizontalPagination = .fit
        info.verticalPagination = .automatic
        info.isHorizontallyCentered = false
        info.isVerticallyCentered = false
        info.jobDisposition = .save
        info.dictionary()[NSPrintInfo.AttributeKey.jobSavingURL] = outURL
        let op = web.printOperation(with: info)
        op.showsPrintPanel = false
        op.showsProgressPanel = false
        op.view?.frame = web.bounds
        op.runModal(for: window, delegate: self, didRun: #selector(done(_:success:contextInfo:)), contextInfo: nil)
    }
    @objc func done(_ op: NSPrintOperation, success: Bool, contextInfo: UnsafeMutableRawPointer?) {
        print("print success:", success)
        NSApp.terminate(nil)
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let r = Renderer(frame: NSRect(x: 0, y: 0, width: 816, height: 1056))
r.web.loadFileURL(inURL, allowingReadAccessTo: inURL.deletingLastPathComponent())
DispatchQueue.main.asyncAfter(deadline: .now() + 60) { print("timeout"); NSApp.terminate(nil) }
app.run()
