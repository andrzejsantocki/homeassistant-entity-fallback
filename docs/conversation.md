# Conversation chains

The shared rules are in [How failover works](how-it-works.md). This page is what is specific to conversation agents.

## An agent is only replaced while it has done nothing

Once an agent has called a tool or produced any text, a second agent would repeat an action or talk over the first. From that point its failure is passed on as it is. It still trips the [circuit breaker](how-it-works.md#circuit-breaker), so the next request goes to the next agent.

Before that point, failover leaves no trace: the next agent reads the question once and nothing from the failed attempt.

## Timeout

The timeout is for the agent's **first sign of life**: the start of a streamed answer, or the whole answer from an agent that shows nothing until it is done. After that the agent may take as long as its tools and its answer need.

Agents differ a lot here. One that streams shows life in about a second; another may show nothing for ten seconds on a long prompt. The default is generous for that reason. Give a primary that streams a short timeout of its own (see [Each engine](configuration.md#each-engine)) so a hang is noticed quickly, and leave slower fallbacks on the chain's.

An agent that does not stop when its time is up is not replaced, because it may still act.

## An error answer is still an answer

"I did not understand" or "there is no such device" does not trigger failover. Only an agent reporting that it could not work at all does.

So a chain is not a way to send what the built-in agent does not understand to a language model. The Assist pipeline's "prefer handling commands locally" option does that.

## History

The conversation continues with whichever agent answers. Each one reads the same history, including turns answered by another agent, tool calls included.

## Each agent is its own

Each agent keeps its own prompt, model and tools. They are not copied from the primary, so a fallback answers the way it was set up to.

## Not supported

Conversation agents that are not entities.
