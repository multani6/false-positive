/* Case file popup. Use: Story.brief(title, story, clues) and Story.verdict(title, text) */
const Story = (() => {
  const css = `
  #caseBox{position:fixed;inset:0;background:rgba(12,18,32,.85);display:flex;
    align-items:center;justify-content:center;padding:16px;z-index:999}
  #caseBox .file{background:#e9dcb8;color:#1d1a14;max-width:520px;width:100%;
    max-height:90vh;overflow:auto;padding:24px;border-top:14px solid #9b1c1c;
    font-family:"Courier New",monospace;line-height:1.6}
  #caseBox h2{margin:0 0 12px}
  #caseBox li{margin-bottom:8px}
  #caseBox button{margin-top:16px;padding:10px 18px;background:#1d1a14;color:#fff;
    border:0;cursor:pointer;font:inherit}`;
  document.head.append(Object.assign(document.createElement("style"), { textContent: css }));

  function add(parent, tag, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    parent.append(el);
    return el;
  }

  function open(title, text, clues, buttonText) {
    document.getElementById("caseBox")?.remove();
    const box = add(document.body, "div", "");
    box.id = "caseBox";
    const file = add(box, "div", "");
    file.className = "file";
    add(file, "h2", "Case: " + title);
    add(file, "p", text);
    if (clues.length) {
      add(file, "strong", "Only you know this:");
      const list = add(file, "ul", "");
      clues.forEach(clue => add(list, "li", clue));
    }
    const button = add(file, "button", buttonText);
    button.onclick = () => box.remove();
    button.focus();
  }

  return {
    brief: (title, story, clues) => open(title, story, clues, "Start investigating"),
    verdict: (title, text) => open(title, text, [], "Close case file")
  };
})();