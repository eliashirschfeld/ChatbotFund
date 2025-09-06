export const availableModels = [
  { id: 'gemini', name: 'Google Gemini' },
  { id: 'openai', name: 'OpenAI GPT' },
  { id: 'claude', name: 'Anthropic Claude' }
] as const;

export type ModelId = typeof availableModels[number]['id'];