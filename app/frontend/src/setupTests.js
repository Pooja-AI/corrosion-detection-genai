import "@testing-library/jest-dom";

// jsdom does not implement URL.createObjectURL; provide a stub for tests.
if (typeof URL.createObjectURL === "undefined") {
  URL.createObjectURL = () => "blob:mock-url";
}

// jsdom does not implement Element.scrollIntoView; provide a stub for tests.
if (typeof window.HTMLElement.prototype.scrollIntoView === "undefined") {
  window.HTMLElement.prototype.scrollIntoView = () => {};
}

