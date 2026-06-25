# Failure 1 & 2: ## What happened
Scenario 1: Invalid Ticker given to the initial state
Scenario 2: Invalid CSV file name given to the initial state and question.
Market and Fundamnetal Agent returned an error, supervisor ended the loop by returning "END" but nothing was captured in the state.

## Where the failure was contained
Stayed in One specialist, did not run the other specialist once an error was received.

## What the supervisor did
Intelligently.

## What I'd change in production
[Specific architectural or code-level fixes.]

## The lesson
You need to capture the state, and update the termination_reason + final_answer upon every termination or error. Dont let the graph silently end without capturing the reason.

In your graph specialist node, you need to handle exceptions when trying to invoke the agent as well, this must be caught using a try block.

# Failure 3: ## What happened
Scenario 3: Force iteration in supervisor.py to exceed iteration count.
Supervisor ended the agent workflow once iteration count was exceeded.

## Where the failure was contained
Contained within the supervisor and the next agent that was forced to invoke.

## What the supervisor did
Intelligently.

## What I'd change in production


## The lesson
You always should capture the iteration count and have a hard stop on the code level using iteration count, in the case the agent hallucinates and auto loops itself.