
import { completeMission, getProgress } from "./progressService.js";

// Private mission answers stay on the backend.
const missions = [
    {
        id: 1,
        title: "Find the Intruder",
        description: "Several failed login attempts were detected. Identify the suspicious IP address.",
        hint: "Look for the IP address associated with repeated failed login attempts.",
        answer: "10.0.0.25",
        points: 100
    },
    {
        id: 2,
        title: "Decrypt the Message",
        description: "The attacker left an encrypted message: VHFXUH. Decode it using Caesar cipher with a shift of 3.",
        hint: "Move each letter 3 positions backwards in the alphabet.",
        answer: "SECURE",
        points: 150
    },
    {
        id: 3,
        title: "Save the Museum",
        description: "A museum server is compromised. Choose the best immediate containment action.",
        hint: "Prevent the compromised server from communicating with the network while preserving evidence.",
        answer: "ISOLATE",
        points: 250
    }
];

// Return public mission information.
// Never send the correct answers to the frontend.
export function getFirewallMissions(playerId) {
    const progress = getProgress(playerId);

    if (!progress) {
        return null;
    }

    return missions.map(({ answer, ...publicMission }) => ({
        ...publicMission,
        completed: progress.completedMissions.includes(publicMission.id)
    }));
}

// Validate a player's answer
export function submitMissionAnswer(playerId, missionId, playerAnswer) {
    const progress = getProgress(playerId);

    if (!progress) {
        return {
            success: false,
            status: "player_not_found",
            message: "Player not found. Please create a player first."
        };
    }

    const id = Number(missionId);
    const mission = missions.find(item => item.id === id);

    if (!mission) {
        return {
            success: false,
            status: "not_found",
            message: "Mission not found."
        };
    }

    if (progress.completedMissions.includes(id)) {
        return {
            success: true,
            status: "already_completed",
            message: "You have already completed this mission.",
            progress
        };
    }

    if (typeof playerAnswer !== "string" || !playerAnswer.trim()) {
        return {
            success: false,
            status: "invalid_answer",
            message: "Please enter an answer."
        };
    }

    const normalizedAnswer = playerAnswer.trim().toUpperCase();
    const correctAnswer = mission.answer.toUpperCase();

    if (normalizedAnswer !== correctAnswer) {
        return {
            success: false,
            status: "incorrect",
            message: "Incorrect answer. Try again!"
        };
    }

    const updatedProgress = completeMission(
        playerId,
        id,
        mission.points
    );

    return {
        success: true,
        status: "completed",
        message: "Correct answer! Mission completed.",
        pointsAwarded: mission.points,
        progress: updatedProgress
    };
}

// Check whether this player's firewall game is completed
export function getFirewallStatus(playerId) {
    const progress = getProgress(playerId);

    if (!progress) {
        return null;
    }

    const totalMissions = missions.length;
    const completedCount = progress.completedMissions.length;
    const gameCompleted = completedCount === totalMissions;

    return {
        gameCompleted,
        completedMissions: completedCount,
        totalMissions,
        score: progress.score,
        message: gameCompleted
            ? "Humanity's digital heritage is safe!"
            : "The museum is still under threat. Complete all missions!"
    };
}
