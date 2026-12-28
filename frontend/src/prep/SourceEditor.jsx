import { useMemo } from 'react'
import CodeMirror, { EditorView } from '@uiw/react-codemirror'
import { python } from '@codemirror/lang-python'
import { cpp } from '@codemirror/lang-cpp'
import { java } from '@codemirror/lang-java'
import { go } from '@codemirror/lang-go'
import { php } from '@codemirror/lang-php'
import { rust } from '@codemirror/lang-rust'
import { javascript } from '@codemirror/lang-javascript'
import { StreamLanguage, indentUnit } from '@codemirror/language'
import { csharp, kotlin, scala } from '@codemirror/legacy-modes/mode/clike'
import { ruby } from '@codemirror/legacy-modes/mode/ruby'
import { swift } from '@codemirror/legacy-modes/mode/swift'
import { oneDark } from '@codemirror/theme-one-dark'
const modes = {
  JavaScript: javascript,
  TypeScript: () => javascript({ typescript: true }),
  Python: python,
  Java: java,
  'C++': cpp,
  C: cpp,
  Go: go,
  PHP: php,
  Rust: rust,
}
const legacy = {
  'C#': csharp,
  Kotlin: kotlin,
  Scala: scala,
  Swift: swift,
  Ruby: ruby,
}
export default function SourceEditor({
  language,
  value,
  onChange,
  readOnly = false,
  example = false,
}) {
  const extensions = useMemo(
    () => [
      modes[language]
        ? modes[language]()
        : legacy[language]
          ? StreamLanguage.define(legacy[language])
          : [],
      indentUnit.of('    '),
      EditorView.lineWrapping,
      EditorView.contentAttributes.of({
        'aria-label': example ? 'Reference code' : 'Source code',
      }),
    ],
    [language, example],
  )
  return (
    <CodeMirror
      value={value}
      onChange={onChange}
      height={example ? '320px' : '380px'}
      editable={!readOnly && !example}
      theme={oneDark}
      extensions={extensions}
      basicSetup={{
        lineNumbers: true,
        foldGutter: true,
        highlightActiveLine: !example,
        indentOnInput: true,
        bracketMatching: true,
        closeBrackets: true,
        autocompletion: !example,
        tabSize: 4,
      }}
    />
  )
}
