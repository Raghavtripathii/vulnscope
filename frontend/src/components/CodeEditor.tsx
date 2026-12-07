"use client";

import Editor, { loader, type OnMount } from "@monaco-editor/react";
import { useEffect, useRef } from "react";

loader.config({
  paths: { vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min/vs" },
});

interface CodeEditorProps {
  value: string;
  language: string;
  onChange: (value: string) => void;
  /** 1-based line to mark as flagged (for example after a failed practice check). */
  highlightLine?: number | null;
  height?: string;
}

export default function CodeEditor({ value, language, onChange, highlightLine = null, height = "24rem" }: CodeEditorProps) {
  const monacoLanguage = language === "python" ? "python" : "javascript";
  const editorRef = useRef<Parameters<OnMount>[0] | null>(null);
  const decorationsRef = useRef<string[]>([]);
  const lineRef = useRef<number | null>(highlightLine);

  function applyHighlight(line: number | null) {
    const editor = editorRef.current;
    if (!editor) return;
    decorationsRef.current = editor.deltaDecorations(
      decorationsRef.current,
      line
        ? [
            {
              range: { startLineNumber: line, startColumn: 1, endLineNumber: line, endColumn: 1 },
              options: { isWholeLine: true, className: "line-flagged", linesDecorationsClassName: "line-flagged-gutter" },
            },
          ]
        : [],
    );
  }

  useEffect(() => {
    lineRef.current = highlightLine;
    applyHighlight(highlightLine);
  }, [highlightLine]);

  return (
    <div className="overflow-hidden" style={{ height }}>
      <Editor
        height="100%"
        language={monacoLanguage}
        theme="vs-dark"
        value={value}
        onChange={(newValue) => onChange(newValue ?? "")}
        onMount={(editor) => {
          editorRef.current = editor;
          applyHighlight(lineRef.current);
        }}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          fontFamily: "var(--font-jetbrains), Menlo, Consolas, monospace",
          scrollBeyondLastLine: false,
          padding: { top: 12, bottom: 12 },
        }}
      />
    </div>
  );
}
