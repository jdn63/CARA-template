/**
 * CARA Platform Navigation Module
 * 
 * Handles jurisdiction selection, navigation between pages,
 * and navbar state management.
 */

import { StorageUtils, DomUtils } from './utils.js';

/**
 * Navigation Controller Class
 */
class NavigationController {
    constructor() {
        this.init();
    }

    /**
     * Initialize navigation functionality
     */
    init() {
        this.updateNavbarDisplay();
        this.setupEventListeners();
    }

    /**
     * Update navbar with selected jurisdiction
     */
    updateNavbarDisplay() {
        const jurisdiction = StorageUtils.getSelectedJurisdiction();
        const regionalGroup = StorageUtils.getSelectedRegionalGroup();
        
        if (jurisdiction) {
            DomUtils.updateElementContent('jurisdiction-display', 
                jurisdiction.name);
        } else {
            DomUtils.updateElementContent('jurisdiction-display', '');
        }
    }

    /**
     * Handle jurisdiction selection
     * @param {string} jurisdictionId - Selected jurisdiction ID
     * @param {string} jurisdictionName - Selected jurisdiction name
     */
    selectJurisdiction(jurisdictionId, jurisdictionName) {
        if (!jurisdictionId) return;

        // Store selection
        StorageUtils.setSelectedJurisdiction(jurisdictionId, jurisdictionName);
        
        // Update navbar
        this.updateNavbarDisplay();
        
        // Navigate to dashboard
        window.location.href = `/dashboard/${jurisdictionId}`;
    }

    /**
     * Handle regional group selection
     * @param {string} groupId - Selected regional group ID
     * @param {string} groupName - Selected regional group name
     */
    selectRegionalGroup(groupId, groupName) {
        if (!groupId) return;

        // Store selection
        StorageUtils.setSelectedRegionalGroup(groupId, groupName);
        
        // Navigate to the regional group dashboard
        window.location.href = `/region/${groupId}`;
    }

    /**
     * Clear all selections (used on home page)
     */
    clearSelections() {
        StorageUtils.clearSelections();
        this.updateNavbarDisplay();
    }

    /**
     * Set up event listeners
     */
    setupEventListeners() {
        // Listen for page visibility changes to update navbar
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                this.updateNavbarDisplay();
            }
        });

        // Listen for storage changes from other tabs
        window.addEventListener('storage', (e) => {
            if (e.key && e.key.includes('selected')) {
                this.updateNavbarDisplay();
            }
        });
    }
}

/**
 * Modal Management for Regional Data
 */
export const ModalManager = {
    /**
     * Show regional group statistics modal.
     * Fetches the generic regional aggregate produced by the regional
     * aggregation engine (an honest rollup across the member jurisdictions).
     * @param {string} groupId - Regional group ID
     */
    async showRegionalGroupStats(groupId) {
        try {
            // Remove existing modal if present
            const existingModal = document.getElementById('regionModal');
            if (existingModal) {
                existingModal.remove();
            }

            const data = await fetch(`/region-data/${groupId}`).then(r => r.json());
            
            if (data.error) {
                console.error('Regional group data error:', data.error);
                return;
            }

            const modalHtml = this.createRegionalGroupModalHtml(groupId, data);
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            
            const modal = new bootstrap.Modal(document.getElementById('regionModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading regional group stats:', error);
        }
    },

    /**
     * Create regional group modal HTML from a generic aggregate payload.
     * @param {string} groupId - Regional group ID
     * @param {Object} data - Regional aggregate { name, score, tier,
     *   tier_color, jurisdiction_count, domains: [{label, score}] }
     * @returns {string} Modal HTML
     */
    createRegionalGroupModalHtml(groupId, data) {
        const name = data.name || `Region ${groupId}`;
        const count = data.jurisdiction_count || 0;
        const score = typeof data.score === 'number'
            ? (data.score * 100).toFixed(1) + '%' : 'N/A';
        const tierColor = data.tier_color || 'secondary';
        const tier = data.tier || 'N/A';

        const domainRows = (data.domains || []).map(d => {
            const dScore = typeof d.score === 'number'
                ? (d.score * 100).toFixed(1) + '%' : 'N/A';
            return `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    ${d.label}
                    <span class="badge bg-secondary rounded-pill">${dScore}</span>
                </li>`;
        }).join('');

        return `
            <div class="modal fade" id="regionModal" tabindex="-1" aria-hidden="true">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header bg-primary text-white">
                            <h5 class="modal-title">${name}</h5>
                            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <div class="d-flex justify-content-between align-items-center mb-3">
                                <span class="text-muted">Aggregate across ${count} jurisdictions</span>
                                <span class="badge bg-${tierColor}">${tier} &middot; ${score}</span>
                            </div>
                            <h6>Domain risk (regional aggregate)</h6>
                            <ul class="list-group mb-3">
                                ${domainRows || '<li class="list-group-item text-muted">No domain data available</li>'}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>`;
    },

    /**
     * Close modal by ID
     * @param {string} modalId - Modal element ID
     */
    closeModal(modalId) {
        const modalElement = document.getElementById(modalId);
        if (modalElement) {
            const modal = bootstrap.Modal.getInstance(modalElement);
            if (modal) {
                modal.hide();
            }
        }
    }
};

// Initialize navigation when DOM is ready
let navigationController;

document.addEventListener('DOMContentLoaded', () => {
    navigationController = new NavigationController();
    
    // Expose functions globally for legacy template compatibility
    window.selectJurisdiction = (id, name) => navigationController.selectJurisdiction(id, name);
    window.selectRegionalGroup = (id, name) => navigationController.selectRegionalGroup(id, name);
    window.showRegionalGroupStats = (id) => ModalManager.showRegionalGroupStats(id);
    window.closeRegionalGroupStats = () => ModalManager.closeModal('regionModal');
});

export default NavigationController;