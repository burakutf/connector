from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import render
from django.conf import settings
import json
import logging
from datetime import datetime

from apps.integration import GitHubCommitPipeline, GitHubCommitSchema
from .models import SyncLog, ProviderChoices

logger = logging.getLogger(__name__)


class SchemaFieldsView(View):
    def get(self, request, provider):
        if provider == "github":
            fields = GitHubCommitSchema.get_available_fields()
            required = GitHubCommitSchema.REQUIRED_FIELDS
            return JsonResponse({
                "provider": provider,
                "available_fields": fields,
                "required_fields": required,
            })
        return JsonResponse({"error": "Unknown provider"}, status=400)


class HomeView(View):
    def get(self, request):
        return render(request, "core/index.html")


@method_decorator(csrf_exempt, name="dispatch")
class SyncCommitsView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in sync request: {str(e)}")
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        repo_name = data.get("repo_name", "").strip().strip("/")
        if not repo_name:
            logger.warning("Sync request without repo_name")
            return JsonResponse({"error": "repo_name is required"}, status=400)
        
        # Validate repo format (owner/repo)
        if "/" not in repo_name or repo_name.count("/") != 1:
            return JsonResponse({"error": "repo_name must be in 'owner/repo' format"}, status=400)

        selected_fields = data.get("fields")
        since = data.get("since")
        until = data.get("until")
        branch = data.get("branch")
        only_new = data.get("only_new", True)
        exclude_ids = data.get("exclude_ids", [])
        token = data.get("token") or settings.GITHUB_TOKEN or None

        if since:
            since = datetime.fromisoformat(since)
        if until:
            until = datetime.fromisoformat(until)

        logger.info(f"Sync request for {repo_name} with {len(selected_fields or [])} fields")
        
        try:
            pipeline = GitHubCommitPipeline(token=token)
            result = pipeline.run(
                repo_name=repo_name,
                selected_fields=selected_fields,
                since=since,
                until=until,
                branch=branch,
                only_new=only_new,
                exclude_ids=exclude_ids,
            )
            logger.info(f"Sync completed for {repo_name}: {result['written_count']} records")
            return JsonResponse(result)
        except ValueError as e:
            logger.error(f"Validation error for {repo_name}: {str(e)}")
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            logger.exception(f"Sync failed for {repo_name}: {str(e)}")
            return JsonResponse({"error": str(e)}, status=500)


class PreviewCommitsView(View):
    def get(self, request):
        repo_name = request.GET.get("repo_name", "").strip().strip("/")
        if not repo_name:
            logger.warning("Preview request without repo_name")
            return JsonResponse({"error": "repo_name is required"}, status=400)
        
        # Validate repo format (owner/repo)
        if "/" not in repo_name or repo_name.count("/") != 1:
            return JsonResponse({"error": "repo_name must be in 'owner/repo' format"}, status=400)

        token = request.GET.get("token") or settings.GITHUB_TOKEN or None
        selected_fields = request.GET.get("fields")
        if selected_fields:
            selected_fields = selected_fields.split(",")
        
        logger.info(f"Preview request for {repo_name} with fields: {selected_fields}")
        
        try:
            pipeline = GitHubCommitPipeline(token=token)
            raw_data = pipeline.extract(repo_name)
            
            # Transform ALL data using selected fields
            if selected_fields:
                transformed_data = pipeline.transform(raw_data, selected_fields)
            else:
                transformed_data = pipeline.transform(raw_data)

            # Filter to get new vs existing counts
            new_records, existing_records = pipeline.filter_new_records(transformed_data)

            # Add is_synced flag to first 50 for preview
            existing_shas = {r.get("sha") for r in existing_records}
            preview_data = transformed_data[:50]
            for item in preview_data:
                item["is_synced"] = item.get("sha") in existing_shas

            result = {
                "total": len(transformed_data),
                "new_count": len(new_records),
                "existing_count": len(existing_records),
                "preview": preview_data,
            }
            logger.info(f"Preview completed for {repo_name}: {len(raw_data)} commits")
            return JsonResponse(result)
        except ValueError as e:
            logger.error(f"Validation error for {repo_name}: {str(e)}")
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            logger.exception(f"Preview failed for {repo_name}: {str(e)}")
            return JsonResponse({"error": str(e)}, status=500)


class SyncLogView(View):
    def get(self, request):
        provider = request.GET.get("provider", ProviderChoices.GITHUB)

        logs = SyncLog.objects.filter(provider=provider)

        logs = logs.order_by("-created_at")[:100]

        return JsonResponse({
            "logs": [
                {
                    "id": log.id,
                    "unique_id": log.unique_id,
                    "provider": log.provider,
                    "written_to": log.written_to,
                    "created_at": log.created_at.isoformat(),
                }
                for log in logs
            ]
        })
