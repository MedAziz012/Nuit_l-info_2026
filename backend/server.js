
import express from "express";
import cors from "cors";
import { getAllRooms, getRoomById } from "./services/roomService.js";
import {
    exploreRoom,
    discoverExhibit,
    completeMission,
    getProgress,
    resetProgress
} from "./services/progressService.js";
const app = express();
const PORT = 3000;

app.use(cors());
app.use(express.json());

// Welcome route
app.get("/", (req, res) => {
    res.json({
        project: "MUSEUM 2046",
        message: "Welcome to the Museum API!",
        status: "running"
    });
});

// Test route
app.get("/api/health", (req, res) => {
    res.json({
        status: "OK",
        message: "Backend is working correctly"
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

// Get visitor progress
app.get("/api/progress", (req, res) => {
    res.json(getProgress());
});

// Explore a room
app.post("/api/progress/rooms/:id", (req, res) => {
    const roomId = Number(req.params.id);

    if (!getRoomById(roomId)) {
        return res.status(404).json({ error: "Room not found" });
    }

    res.json(exploreRoom(roomId));
});

// Discover an exhibition
app.post("/api/progress/exhibits/:id", (req, res) => {
    res.json(discoverExhibit(req.params.id));
});

// Complete a mission
app.post("/api/progress/missions/:id", (req, res) => {
    const { points } = req.body;

    if (!Number.isInteger(points) || points < 0) {
        return res.status(400).json({
            error: "Valid non-negative points are required"
        });
    }

    res.json(completeMission(req.params.id, points));
});

// Reset progress
app.delete("/api/progress", (req, res) => {
    res.json(resetProgress());
});

app.listen(PORT, () => {
    console.log(`MUSEUM 2046 API running at http://localhost:${PORT}`);
});
