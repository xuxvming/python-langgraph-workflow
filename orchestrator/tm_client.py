def parse_prd() -> dict:
    return {
        "tasks": [
            {
                "id": 1,
                "title": "Design login page",
                "description": "Create the UI layout for the login screen.",
                "status": "pending",
                "dependencies": [],
                "priority": "high",
                "details": "Mock the UI in Figma including all error states.",
                "testStrategy": "Reviewed by product and UX teams.",
                "subtasks": [
                    {
                        "id": 101,
                        "title": "Create Figma mockup",
                        "description": "Sketch login screen with email, password, and error messages.",
                        "status": "pending",
                        "dependencies": [],
                        "priority": "medium",
                        "details": "Use company design system.",
                        "testStrategy": "Mockup shared and approved in Slack.",
                        "subtasks": [],
                    },
                    {
                        "id": 102,
                        "title": "Add responsive variants",
                        "description": "Ensure design works on mobile and desktop.",
                        "status": "pending",
                        "dependencies": [101],
                        "priority": "low",
                        "details": "Use Figma Auto Layout.",
                        "testStrategy": "Manual inspection on different screen sizes.",
                        "subtasks": [],
                    },
                ],
            },
            {
                "id": 2,
                "title": "Implement login backend",
                "description": "Develop API endpoint for user login with JWT token issuance.",
                "status": "pending",
                "dependencies": [1],
                "priority": "high",
                "details": "Use FastAPI and SQLAlchemy for implementation.",
                "testStrategy": "Unit tests and Postman collection.",
                "subtasks": [],
            },
        ],
        # need modify TM to output this
        "plan": {
            "steps": [
                {
                    "bind_task": 1,
                    "action": "Docs.UpsertPage",
                    "on": "after:status:in-progress",
                    "args_template": {
                        "database_id": "design-docs",
                        "properties": {
                            "Name": {
                                "title": [{"text": {"content": "Login Design Doc"}}]
                            }
                        },
                    },
                    "conetxt_fields": [
                        "title",
                        "description",
                        "details",
                        "testStrategy",
                        "subtasks",
                    ],
                },
                {
                    "bind_task": 2,
                    "action": "Comms.SendMessage",
                    "on": "after:status:done",
                    "args_template": {
                        "channel": "#dev-backend",
                        "text": "Login backend API completed",
                    },
                    "context_fields": [
                        "title",
                        "description",
                        "details",
                        "testStrategy",
                    ],
                },
            ],
        },
    }
