import axios from "axios";
import type { ChatResponse } from "@/types/chat";
import { API_URL } from "@/utils/consts";

const axiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json"
  }
});

export async function askQuestion(question: string) {
  const response = await axiosInstance.post<ChatResponse>("/chat", {
    question
  });
  return response.data;
}
