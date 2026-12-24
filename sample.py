"""Original questions for the local, credential-free walkthrough."""

from datetime import datetime


def sample_set():
    questions = [
        {
            "topic": "Vector projections",
            "difficulty": "medium",
            "type": "computational",
            "question": r"Find the projection of $u = (4, 2)$ onto $v = (1, 1)$. What component of $u$ is perpendicular to $v$?",
            "solution": r"""Compute the two dot products. $u \cdot v = 6$ and $v \cdot v = 2$.
$$\operatorname{proj}_v u = \frac{6}{2}(1,1) = (3,3)$$
Subtract the projection from $u$ to get $(1,-1)$. Its dot product with $v$ is zero, confirming that it is perpendicular.""",
        },
        {
            "topic": "Linear independence",
            "difficulty": "easy",
            "type": "conceptual",
            "question": r"Are $(2, -1)$ and $(-6, 3)$ linearly independent? Explain your reasoning.",
            "solution": r"The second vector is $-3$ times the first. Adding three copies of the first vector to the second gives zero, so the vectors are linearly dependent.",
        },
        {
            "topic": "Eigenvalues",
            "difficulty": "medium",
            "type": "computational",
            "question": r"Find both eigenvalues of the matrix $$A = \begin{pmatrix}3&1\\1&3\end{pmatrix}.$$",
            "solution": r"""Solve $\det(A-\lambda I)=0$.
$$(3-\lambda)^2 - 1 = 0$$
This gives $3-\lambda=\pm 1$, so the eigenvalues are $2$ and $4$.""",
        },
    ]
    return {
        "course": "Linear algebra · Sample",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "requested_count": len(questions),
        "requested_difficulty": "mixed",
        "questions": questions,
    }
