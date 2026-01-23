from dataclasses import dataclass

# Example commit data structure from GitHub API
#   {
#     "sha": "babd4a9c7cee13c13508838a35fc4db03e6b51e0",
#     "node_id": "C_kwDOQ-MxpdoAKGJhYmQ0YTljN2NlZTEzYzEzNTA4ODM4YTM1ZmM0ZGIwM2U2YjUxZTA",
#     "commit": {
#       "author": {
#         "name": "Alan Justino da Silva",
#         "email": "alan.justino@yahoo.com.br",
#         "date": "2026-01-19T22:06:13Z"
#       },
#       "committer": {
#         "name": "GitHub",
#         "email": "noreply@github.com",
#         "date": "2026-01-19T22:06:13Z"
#       },
#       "message": "Merge pull request #371 from alanjds/pyup-update-mypy-1.10.0-to-1.13.0\n\nUpdate mypy to 1.13.0",
#       "tree": {
#         "sha": "af5cc4bd5828b82bdf86868496323bffac732a15",
#         "url": "https://api.github.com/repos/felixxm/drf-nested-routers/git/trees/af5cc4bd5828b82bdf86868496323bffac732a15"
#       },
#       "url": "https://api.github.com/repos/felixxm/drf-nested-routers/git/commits/babd4a9c7cee13c13508838a35fc4db03e6b51e0",
#       "comment_count": 0,
#       "verification": {
#         "verified": true,
#         "reason": "valid",
#         "signature": "-----BEGIN PGP SIGNATURE-----\n\nwsFcBAABCAAQBQJpbqrVCRC1aQ7uu5UhlAAAkAoQALCEHnVNXXYIAFnzk5vBLKIx\n2py9D5WsP5/g1R3YjT3PyJKREc1EtgBmtOioLaf7ymFT4THJdfBW5phJE3zSekP6\n6W3ncadIPsK8Cv+loz+E550TT0gLyPRHD4oRzGzuQohQtAYu1RCAo1IGaiH5O5C5\na+zLbj0koQTsGuSNmC72ZRru1ezs2zPsj+Fkfxa/rfKBz9erNkARciymrGp6sf9P\njjNThKvjvcloohFz8Rn/ptFzEJNeFwGlfjoDC504y5NWUvEAj3xO3Wy6sbhAOEMp\n6X3kmJU0/NlrFr+q3qF4ePjXLoox0NVOTuskQAs65SiZcKivrBCv/P6pnUtm/B3x\ne3DjiBwqKKzMoSUOZUPUdVnLFjLGR+66xAPZtgsFNTHMmtK75BJOrqcbw7Zo1MJZ\nbuhsR7eRv5ptQ4s3lHYucUnEv4IjSObCDNVQ+t0f8fZ2SbuiyFnB76hEhk49zh20\n9JBsCr+cwv3kqPQjZOEjEsKqnF9n1tTWKtllLWke+KUeN9Eha0aisqW67wrA81D8\nudSE0EPcihFMt1u/wCXo9ngHV/WA23NBhJdZslOjHiAFPE3pqkyRrMLHMQNd5iq1\nA+StPshrEaBgrJIuTV/ALQprwVUhqD4TBhsbVNyoyd4AC031qo8bS6WWPpHs9T6/\nyi3+KlxpWwZqA+U0OCN+\n=OE/D\n-----END PGP SIGNATURE-----\n",
#         "payload": "tree af5cc4bd5828b82bdf86868496323bffac732a15\nparent 064809c7f2359a6b97e487236b14ae898b29367f\nparent c4886c35a553d2841bd05dfb66c8a8ad88173337\nauthor Alan Justino da Silva <alan.justino@yahoo.com.br> 1768860373 -0300\ncommitter GitHub <noreply@github.com> 1768860373 -0300\n\nMerge pull request #371 from alanjds/pyup-update-mypy-1.10.0-to-1.13.0\n\nUpdate mypy to 1.13.0",
#         "verified_at": "2026-01-19T22:06:14Z"
#       }
#     },
#     "url": "https://api.github.com/repos/felixxm/drf-nested-routers/commits/babd4a9c7cee13c13508838a35fc4db03e6b51e0",
#     "html_url": "https://github.com/felixxm/drf-nested-routers/commit/babd4a9c7cee13c13508838a35fc4db03e6b51e0",
#     "comments_url": "https://api.github.com/repos/felixxm/drf-nested-routers/commits/babd4a9c7cee13c13508838a35fc4db03e6b51e0/comments",
#     "author": {
#       "login": "alanjds",
#       "id": 155623,
#       "node_id": "MDQ6VXNlcjE1NTYyMw==",
#       "avatar_url": "https://avatars.githubusercontent.com/u/155623?v=4",
#       "gravatar_id": "",
#       "url": "https://api.github.com/users/alanjds",
#       "html_url": "https://github.com/alanjds",
#       "followers_url": "https://api.github.com/users/alanjds/followers",
#       "following_url": "https://api.github.com/users/alanjds/following{/other_user}",
#       "gists_url": "https://api.github.com/users/alanjds/gists{/gist_id}",
#       "starred_url": "https://api.github.com/users/alanjds/starred{/owner}{/repo}",
#       "subscriptions_url": "https://api.github.com/users/alanjds/subscriptions",
#       "organizations_url": "https://api.github.com/users/alanjds/orgs",
#       "repos_url": "https://api.github.com/users/alanjds/repos",
#       "events_url": "https://api.github.com/users/alanjds/events{/privacy}",
#       "received_events_url": "https://api.github.com/users/alanjds/received_events",
#       "type": "User",
#       "user_view_type": "public",
#       "site_admin": false
#     },
#     "committer": {
#       "login": "web-flow",
#       "id": 19864447,
#       "node_id": "MDQ6VXNlcjE5ODY0NDQ3",
#       "avatar_url": "https://avatars.githubusercontent.com/u/19864447?v=4",
#       "gravatar_id": "",
#       "url": "https://api.github.com/users/web-flow",
#       "html_url": "https://github.com/web-flow",
#       "followers_url": "https://api.github.com/users/web-flow/followers",
#       "following_url": "https://api.github.com/users/web-flow/following{/other_user}",
#       "gists_url": "https://api.github.com/users/web-flow/gists{/gist_id}",
#       "starred_url": "https://api.github.com/users/web-flow/starred{/owner}{/repo}",
#       "subscriptions_url": "https://api.github.com/users/web-flow/subscriptions",
#       "organizations_url": "https://api.github.com/users/web-flow/orgs",
#       "repos_url": "https://api.github.com/users/web-flow/repos",
#       "events_url": "https://api.github.com/users/web-flow/events{/privacy}",
#       "received_events_url": "https://api.github.com/users/web-flow/received_events",
#       "type": "User",
#       "user_view_type": "public",
#       "site_admin": false
#     },
#     "parents": [
#       {
#         "sha": "064809c7f2359a6b97e487236b14ae898b29367f",
#         "url": "https://api.github.com/repos/felixxm/drf-nested-routers/commits/064809c7f2359a6b97e487236b14ae898b29367f",
#         "html_url": "https://github.com/felixxm/drf-nested-routers/commit/064809c7f2359a6b97e487236b14ae898b29367f"
#       },
#       {
#         "sha": "c4886c35a553d2841bd05dfb66c8a8ad88173337",
#         "url": "https://api.github.com/repos/felixxm/drf-nested-routers/commits/c4886c35a553d2841bd05dfb66c8a8ad88173337",
#         "html_url": "https://github.com/felixxm/drf-nested-routers/commit/c4886c35a553d2841bd05dfb66c8a8ad88173337"
#       }
#     ]
#   }


class GitHubSchema:
    @dataclass
    class Author:
        name: str
        email: str
        date: str

    @dataclass
    class User:
        login: str
        id: int
        avatar_url: str
        url: str
        html_url: str
        type: str

    @dataclass
    class Tree:
        sha: str
        url: str

    @dataclass
    class Verification:
        verified: bool
        reason: str
        signature: str
        payload: str
        verified_at: str

    @dataclass
    class CommitData:
        author: "GitHubSchema.Author"
        committer: "GitHubSchema.Author"
        message: str
        tree: "GitHubSchema.Tree"
        url: str
        comment_count: int
        verification: "GitHubSchema.Verification"

    @dataclass
    class ParentCommit:
        sha: str
        url: str
        html_url: str

    @dataclass
    class Commit:
        sha: str
        node_id: str
        commit: "GitHubSchema.CommitData"
        url: str
        html_url: str
        comments_url: str
        author: "GitHubSchema.User"
        committer: "GitHubSchema.User"
        parents: list["GitHubSchema.ParentCommit"]
