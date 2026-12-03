
const progress = {
    exploredRooms: [],
    discoveredExhibits: [],
    completedMissions: [],
    score: 0
};

// Mark a room as explored
export function exploreRoom(roomId) {
    roomId = Number(roomId);

    if (!progress.exploredRooms.includes(roomId)) {
        progress.exploredRooms.push(roomId);
    }

    return progress;
}

// Mark an exhibition as discovered
export function discoverExhibit(exhibitId) {
    if (!progress.discoveredExhibits.includes(exhibitId)) {
        progress.discoveredExhibits.push(exhibitId);
    }

    return progress;
}

// Mark a mission as completed
export function completeMission(missionId, points) {
    missionId = Number(missionId);

    if (!progress.completedMissions.includes(missionId)) {
        progress.completedMissions.push(missionId);
        progress.score += Number(points);
    }

    return progress;
}

// Get visitor progress
export function getProgress() {
    return progress;
}

// Reset visitor progress
export function resetProgress() {
    progress.exploredRooms = [];
    progress.discoveredExhibits = [];
    progress.completedMissions = [];
    progress.score = 0;

    return progress;
}
