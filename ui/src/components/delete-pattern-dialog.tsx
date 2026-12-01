import { useState } from "react";
import { useParams } from "react-router";
import { deletePpm } from "@/api/client";
import {
	AlertDialog,
	AlertDialogAction,
	AlertDialogCancel,
	AlertDialogContent,
	AlertDialogDescription,
	AlertDialogFooter,
	AlertDialogHeader,
	AlertDialogTitle,
	AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { useColombusStore } from "@/store";

interface DeletePatternDialogProps {
	patternId?: string;
	patternName?: string;
	render: React.ReactElement;
}

export default function DeletePatternDialog({
	patternId,
	patternName,
	render,
}: DeletePatternDialogProps) {
	const resetCurrentPattern = useColombusStore(
		(state) => state.resetCurrentPattern,
	);
	const { projectId } = useParams<{ projectId: string }>();
	const [open, setOpen] = useState(false);
	return (
		<AlertDialog open={open} onOpenChange={setOpen}>
			<AlertDialogTrigger render={render} />
			<AlertDialogContent>
				<AlertDialogHeader>
					<AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
					<AlertDialogDescription>
						This action cannot be undone. This will permanently delete the
						pattern: <p className="font-bold">{patternName}</p>
					</AlertDialogDescription>
				</AlertDialogHeader>
				<AlertDialogFooter>
					<AlertDialogCancel>Cancel</AlertDialogCancel>
					<AlertDialogAction
						onClick={() => {
							if (projectId !== undefined && patternId !== undefined) {
								deletePpm(projectId, patternId)
									.then(resetCurrentPattern)
									.finally(() => setOpen(false));
							}
						}}
					>
						Continue
					</AlertDialogAction>
				</AlertDialogFooter>
			</AlertDialogContent>
		</AlertDialog>
	);
}
