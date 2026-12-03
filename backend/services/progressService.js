
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const currentDirectory = path.dirname(fileURLToPath(import.meta.url));

const progressFile = path.join(
    currentDirectory,
    "../data/progress.json"
);

// Load saved progress when the server starts
function loadProgress() {
    try {
        const data = fs.readFileSync(progressFile, "utf8");
        return JSON.parse(data);
    } catch (error) {
        if (error.code === "ENOENT") {
            return {};
        }

        throw error;
    }
}

const playersProgress = loadProgress();

// Save all players' progress to the JSON file
function saveProgress() {
    fs.writeFileSync(
        progressFile,
        JSON.stringify(playersProgress, null, 2),
        "utf8"
    );
}

// Create initial progress for a player
export function createPlayerProgress(playerId) {
    if (!playersProgress[playerId]) {
        playersProgress[playerId] = {
            exploredRooms: [],
            discoveredExhibits: [],
            completedMissions: [],
            score: 0
        };

        saveProgress();
    }

    return playersProgress[playerId];
}

// Get one player's progress
export function getProgress(playerId) {
    return playersProgress[playerId] || null;
}

// Mark a room as explored
export function exploreRoom(playerId, roomId) {
    const progress = getProgress(playerId);

    if (!progress) return null;

    roomId = Number(roomId);

    if (!progress.exploredRooms.includes(roomId)) {
        progress.exploredRooms.push(roomId);
        saveProgress();
    }

    return progress;
}

// Mark an exhibition as discovered
export function discoverExhibit(playerId, exhibitId) {
    const progress = getProgress(playerId);

    if (!progress) return null;

    if (!progress.discoveredExhibits.includes(exhibitId)) {
        progress.discoveredExhibits.push(exhibitId);
        saveProgress();
    }

    return progress;
}

// Complete a mission and award points
export function completeMission(playerId, missionId, points) {
    const progress = getProgress(playerId);

    if (!progress) return null;

    missionId = Number(missionId);

    if (!progress.completedMissions.includes(missionId)) {
        progress.completedMissions.push(missionId);
        progress.score += points;
        saveProgress();
    }

    return progress;
}

// Reset one player's progress
export function resetProgress(playerId) {
    if (!playersProgress[playerId]) return null;

    playersProgress[playerId] = {
        exploredRooms: [],
        discoveredExhibits: [],
        completedMissions: [],
        score: 0
    };

    saveProgress();

    return playersProgress[playerId];
}
