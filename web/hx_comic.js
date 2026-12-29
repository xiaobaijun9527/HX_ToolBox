import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "HX_ToolBox.Comic",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        try {
            if (nodeData.name === "HX_ComicPromptParser") {
                const orig = nodeType.prototype.onNodeCreated || function () { };
                nodeType.prototype.onNodeCreated = function () {
                    const r = orig.apply(this, arguments);
                    this.size = [440, 260];
                    return r;
                };
            }
            if (nodeData.name === "HX_ComicTextRenderer") {
                const orig = nodeType.prototype.onNodeCreated || function () { };
                nodeType.prototype.onNodeCreated = function () {
                    const r = orig.apply(this, arguments);
                    this.size = [340, 380];
                    return r;
                };
            }
            if (nodeData.name === "HX_AutoBubbleTextRenderer") {
                const orig = nodeType.prototype.onNodeCreated || function () { };
                nodeType.prototype.onNodeCreated = function () {
                    const r = orig.apply(this, arguments);
                    this.size = [400, 560];
                    return r;
                };
            }
        } catch (e) {
            console.warn("[HX_ToolBox.Comic] JS skipped:", e);
        }
    },
});
