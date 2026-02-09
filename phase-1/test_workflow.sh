#!/bin/bash
# Test script for Todo Console App

echo "=== Todo Console Test Workflow ==="
echo ""

echo "1. Add task with title only"
python -m src.main add "Buy groceries"
echo ""

echo "2. Add task with title and description"
python -m src.main add "Call mom" --description "Ask about dinner plans"
echo ""

echo "3. List all tasks"
python -m src.main list
echo ""

echo "4. Mark task 1 as complete"
python -m src.main complete 1
echo ""

echo "5. List tasks again (should show task 1 as complete)"
python -m src.main list
echo ""

echo "6. Update task 2"
python -m src.main update 2 --title "Call mom about dinner"
echo ""

echo "7. List tasks (should show updated title)"
python -m src.main list
echo ""

echo "8. Mark task 1 as incomplete"
python -m src.main incomplete 1
echo ""

echo "9. Delete task 2"
python -m src.main delete 2
echo ""

echo "10. List tasks (should only show task 1)"
python -m src.main list
echo ""

echo "=== Test Complete ==="
