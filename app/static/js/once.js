// A second tap while a form is on its way would send it twice.
let sent = false;
addEventListener("submit", (e) => (sent ? e.preventDefault() : (sent = true)));
addEventListener("pageshow", () => (sent = false));
