import { toast } from "sonner";
import { getApiErrorMessage, isBadRequest } from "@/api/client";

export function reportPatternError(
	error: unknown,
	fallback: string,
	setBackendError: (error: string | null) => void,
) {
	const message = getApiErrorMessage(error, fallback);
	if (isBadRequest(error)) {
		setBackendError(message);
	} else {
		toast.error(message);
	}
}
