import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "Fill-Nodes.appearance", // Extension name
    async nodeCreated(node) {
        // Check if the node's comfyClass starts with "HX_"
        if (node.comfyClass.startsWith("HX_")) {
            // Apply styling
            node.color = "#16727c";
            node.bgcolor = "#4F0074";


        }
    }
});
