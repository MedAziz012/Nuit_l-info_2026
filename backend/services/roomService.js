
import { rooms } from "../data/rooms.js";

export function getAllRooms() {
    return rooms;
}

export function getRoomById(id) {
    return rooms.find(room => room.id === Number(id)) || null;
}
