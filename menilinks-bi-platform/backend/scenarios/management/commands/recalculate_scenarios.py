#!/usr/bin/env python3
"""
Management command to recalculate scenario results with improved logic
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from scenarios.models import Scenario, ScenarioResult
from scenarios.what_if_service import WhatIfScenarioService
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Recalculate all scenario results with improved calculation logic'

    def add_arguments(self, parser):
        parser.add_argument(
            '--scenario-id',
            type=int,
            help='Recalculate specific scenario by ID',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be recalculated without making changes',
        )

    def handle(self, *args, **options):
        scenario_id = options.get('scenario_id')
        dry_run = options.get('dry_run', False)
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made'))
        
        # Get scenarios to recalculate
        if scenario_id:
            scenarios = Scenario.objects.filter(id=scenario_id)
            if not scenarios.exists():
                self.stdout.write(self.style.ERROR(f'Scenario with ID {scenario_id} not found'))
                return
        else:
            scenarios = Scenario.objects.all()
        
        self.stdout.write(f'Found {scenarios.count()} scenarios to recalculate')
        
        service = WhatIfScenarioService()
        recalculated_count = 0
        error_count = 0
        
        for scenario in scenarios:
            try:
                self.stdout.write(f'Processing scenario: {scenario.name} (ID: {scenario.id})')
                
                if dry_run:
                    self.stdout.write(f'  Would recalculate results for: {scenario.name}')
                    continue
                
                # Delete existing results
                old_results_count = scenario.results.count()
                scenario.results.all().delete()
                self.stdout.write(f'  Deleted {old_results_count} old results')
                
                # Recalculate using the service
                try:
                    results = service.run_scenario_analysis(str(scenario.id))
                    recalculated_count += 1
                    self.stdout.write(self.style.SUCCESS(f'  ✓ Successfully recalculated'))
                    
                    # Show new results
                    new_result = scenario.results.first()
                    if new_result:
                        self.stdout.write(f'    Revenue: R{new_result.total_revenue:,.2f}')
                        self.stdout.write(f'    Profit: R{new_result.net_profit:,.2f}')
                        self.stdout.write(f'    Margin: {new_result.profit_margin:.2f}%')
                    
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  ✗ Failed to recalculate: {str(e)}'))
                    error_count += 1
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error processing scenario {scenario.id}: {str(e)}'))
                error_count += 1
        
        # Summary
        if not dry_run:
            self.stdout.write('\n' + '='*50)
            self.stdout.write(f'Recalculation Summary:')
            self.stdout.write(f'  Successfully recalculated: {recalculated_count}')
            self.stdout.write(f'  Errors: {error_count}')
            self.stdout.write(f'  Total scenarios: {scenarios.count()}')
            
            if recalculated_count > 0:
                self.stdout.write(self.style.SUCCESS('\n✓ Scenario recalculation completed successfully!'))
            else:
                self.stdout.write(self.style.ERROR('\n✗ No scenarios were successfully recalculated'))
        else:
            self.stdout.write(f'\nDry run completed. Would process {scenarios.count()} scenarios.')
