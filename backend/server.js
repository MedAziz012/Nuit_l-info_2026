
import express from "express";
import cors from "cors";
import { randomUUID } from "node:crypto";

import { getAllRooms, getRoomById } from "./services/roomService.js";

import {
    createPlayerProgress,
    exploreRoom,
    discoverExhibit,
    getProgress,
    resetProgress
} from "./services/progressService.js";

import {
    getFirewallMissions,
    submitMissionAnswer,
    getFirewallStatus
} from "./services/firewallService.js";

const app = express();
const PORT = 3000;

app.use(cors());
app.use(express.json());

// Helper: check the visitor's player ID
function getPlayerId(req, res) {
    const playerId = req.headers["x-player-id"];

    if (
        typeof playerId !== "string" ||
        !getProgress(playerId)
    ) {
        res.status(401).json({
            error: "Valid player ID is required. Create a player first."
        });

        return null;
    }

    return playerId;
}

// Welcome route
app.get("/", (req, res) => {
    res.json({
        project: "MUSEUM 2046",
        message: "Welcome to the Museum API!",
        status: "running"
    });
});

// Health check
app.get("/api/health", (req, res) => {
    res.json({
        status: "OK",
        message: "Backend is working correctly"
    });
});

// Create a new visitor
app.post("/api/players", (req, res) => {
    const playerId = randomUUID();
    const progress = createPlayerProgress(playerId);

    res.status(201).json({
        message: "Player created successfully.",
        playerId,
        progress
    });
});

// Get all museum rooms
app.get("/api/rooms", (req, res) => {
    res.json(getAllRooms());
});

// Get one room by ID
app.get("/api/rooms/:id", (req, res) => {
    const room = getRoomById(req.params.id);

    if (!room) {
        return res.status(404).json({
            error: "Room not found"
        });
    }

    res.json(room);
});

// Get this visitor's progress
app.get("/api/progress", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    res.json(getProgress(playerId));
});

// Explore a room
app.post("/api/progress/rooms/:id", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    const roomId = Number(req.params.id);

    if (!getRoomById(roomId)) {
        return res.status(404).json({
            error: "Room not found"
        });
    }

    res.json(exploreRoom(playerId, roomId));
});

// Discover an exhibition
app.post("/api/progress/exhibits/:id", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    res.json(discoverExhibit(playerId, req.params.id));
});

// Get this visitor's firewall missions
app.get("/api/firewall/missions", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    res.json(getFirewallMissions(playerId));
});

// Get this visitor's firewall game status
app.get("/api/firewall/status", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    res.json(getFirewallStatus(playerId));
});

// Submit an answer to a firewall mission
app.post("/api/firewall/missions/:id/answer", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    const { answer } = req.body || {};

    const result = submitMissionAnswer(
        playerId,
        req.params.id,
        answer
    );

    if (result.status === "not_found") {
        return res.status(404).json(result);
    }

    if (
        result.status === "invalid_answer" ||
        result.status === "incorrect"
    ) {
        return res.status(400).json(result);
    }

    res.json(result);
});

// Reset only this visitor's progress
app.delete("/api/progress", (req, res) => {
    const playerId = getPlayerId(req, res);
    if (!playerId) return;

    res.json(resetProgress(playerId));
});

// Start server
app.listen(PORT, () => {
    console.log(`MUSEUM 2046 API running at http://localhost:${PORT}`);
});
