// Work only in a newly opened foreground Edge app window. No screen coordinates,
// keystrokes, microphone access, page scripts, or traversal of conversation text.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Automation;
using System.Windows.Forms;

class DotWindow {
    delegate bool Visitor(IntPtr hwnd, IntPtr param);
    [DllImport("user32.dll")] static extern bool EnumWindows(Visitor visit, IntPtr param);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd, out int pid);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)]
    static extern int GetClassName(IntPtr hwnd, StringBuilder name, int count);
    [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr hwnd, IntPtr after,
        int x, int y, int width, int height, uint flags);

    static bool Edge(IntPtr hwnd, string file) {
        var name = new StringBuilder(100);
        GetClassName(hwnd, name, 100);
        if (name.ToString() != "Chrome_WidgetWin_1") return false;
        int pid;
        GetWindowThreadProcessId(hwnd, out pid);
        using (var proc = Process.GetProcessById(pid))
            return String.Equals(proc.MainModule.FileName,file,StringComparison.OrdinalIgnoreCase);
    }

    static bool Matches(AutomationElement doc, string url) {
        object value;
        return doc != null && !doc.Current.IsOffscreen &&
            doc.TryGetCurrentPattern(ValuePattern.Pattern, out value) &&
            ((ValuePattern)value).Current.Value.TrimEnd('/') == url;
    }

    static int Open(string file, string url, string action) {
        var existing = new HashSet<IntPtr>();
        if (!EnumWindows(delegate(IntPtr h,IntPtr unused) {
            existing.Add(h); return true;
        }, IntPtr.Zero)) return 1;
        Process.Start(new ProcessStartInfo(file, "--app="+url+" --window-size=465,660") {
            UseShellExecute=false
        });
        var timer = Stopwatch.StartNew();
        IntPtr selected = IntPtr.Zero;
        bool positioned = false;
        int stage = 10;
        while (timer.ElapsedMilliseconds < 12000) {
            Thread.Sleep(240);
            var h = GetForegroundWindow();
            if (selected != IntPtr.Zero && selected != h) return 2;
            if (h == IntPtr.Zero || existing.Contains(h) || !IsWindowVisible(h)) continue;
            AutomationElement doc, button;
            object invoke;
            try {
                if (!Edge(h,file)) continue;
                stage=11;
                var window = AutomationElement.FromHandle(h);
                doc = window.FindFirst(TreeScope.Descendants,
                    new PropertyCondition(AutomationElement.ControlTypeProperty,ControlType.Document));
                if (doc==null) continue;
                stage=12;
                if (!Matches(doc,url)) continue;
                stage=13;
                selected=h;
                if (!positioned) {
                    var area=Screen.FromHandle(h).WorkingArea;
                    int w=Math.Min(area.Width,465), height=Math.Min(area.Height,660);
                    positioned=SetWindowPos(h,new IntPtr(-1),area.Right-w-8,
                        Math.Max(area.Top,area.Bottom-height-12),w,height,0x10);
                    if (action=="chat") return 4;
                    continue;
                }
                var candidates=doc.FindAll(TreeScope.Descendants,new AndCondition(
                    new PropertyCondition(AutomationElement.ControlTypeProperty,ControlType.Button),
                    new OrCondition(new PropertyCondition(AutomationElement.NameProperty,"发起通话"),
                                    new PropertyCondition(AutomationElement.NameProperty,"Start call"),
                                    new PropertyCondition(AutomationElement.NameProperty,"Start a call"))));
                stage=14;
                if (candidates.Count!=1) continue;
                button=candidates[0];
                stage=15;
                if (!button.Current.IsEnabled || button.Current.IsOffscreen) continue;
                stage=16;
                if (button.TryGetCurrentPattern(TogglePattern.Pattern,out invoke)) {
                    if (((TogglePattern)invoke).Current.ToggleState!=ToggleState.Off) return 2;
                } else if (!button.TryGetCurrentPattern(InvokePattern.Pattern,out invoke)) continue;
                if (GetForegroundWindow()!=h || !Matches(doc,url) ||
                    timer.ElapsedMilliseconds >= 12000) return 2;
            } catch (ElementNotAvailableException) { continue; }
              catch (InvalidOperationException) { continue; }
              catch (COMException) { continue; }
            if (action!="call") return 3;
            // A single invocation, never retry after delivery (even after a timeout).
            if (invoke is TogglePattern) ((TogglePattern)invoke).Toggle();
            else ((InvokePattern)invoke).Invoke();
            return 0;
        }
        return action=="check" ? stage : 2;
    }

    [MTAThread] static int Main(string[] args) {
        if (args.Length!=3 || !Regex.IsMatch(args[1],@"\Ahttps://chatgpt\.com/dots/[a-zA-Z0-9_~-]{8,256}\z") ||
            !new List<string>{"check","chat","call"}.Contains(args[2])) return 1;
        try { return Open(args[0],args[1],args[2]); }
        catch (Exception) { return 2; }
    }
}

