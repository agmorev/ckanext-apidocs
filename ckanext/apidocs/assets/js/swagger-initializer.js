/* global SwaggerUIBundle, SwaggerUIStandalonePreset */
/**
 * Swagger UI initializer.
 *
 * Reads the page configuration rendered by the blueprint
 * (`#apidocs-config`), creates the Swagger UI instance and renders the
 * `x-badges` extension of the operations.
 */
(function (window, document) {
  "use strict";

  var BADGES = {
    core: "badge-core",
    chained: "badge-chained",
    "side-effect-free": "badge-side-effect-free",
  };

  function readConfig() {
    var node = document.getElementById("apidocs-config");

    if (!node) {
      return {};
    }

    try {
      return JSON.parse(node.textContent || "{}") || {};
    } catch (err) {
      window.console.warn("[apidocs] invalid page configuration", err);
      return {};
    }
  }

  function badgeClass(name) {
    var key = String(name).toLowerCase();
    return BADGES[key] || "badge-extension";
  }

  function summaryMethod(summary) {
    var match = /opblock-summary-([a-z]+)/.exec(summary.className || "");
    return match ? match[1] : null;
  }

  function summaryPath(summary) {
    var node = summary.querySelector(".opblock-summary-path");

    if (!node) {
      return null;
    }

    return (node.getAttribute("data-path") || node.textContent || "").trim();
  }

  function appendBadge(wrapper, name) {
    var badge = document.createElement("span");
    badge.className = "opblock-badge " + badgeClass(name);
    badge.textContent = name;
    wrapper.appendChild(badge);
  }

  /**
   * Copy the badges of each operation next to its path.
   *
   * Swagger UI does not render custom `x-badges` extensions, so the badges
   * are looked up in the page configuration and appended to the operation
   * summary whenever it is added to the DOM.
   */
  function decorate(root, badges) {
    var summaries = root.querySelectorAll(".opblock-summary");

    Array.prototype.forEach.call(summaries, function (summary) {
      if (summary.getAttribute("data-apidocs-badges")) {
        return;
      }

      summary.setAttribute("data-apidocs-badges", "done");

      var path = summaryPath(summary);
      var method = summaryMethod(summary);
      var entry = path && badges ? badges[path] : null;
      var values = entry && method ? entry[method] : null;

      if (!values || !values.length) {
        return;
      }

      var wrapper =
        summary.querySelector(".opblock-summary-path-description-wrapper") ||
        summary;

      values.forEach(function (name) {
        appendBadge(wrapper, name);
      });
    });
  }

  function watchBadges(container, badges) {
    if (!badges || !Object.keys(badges).length) {
      return;
    }

    decorate(container, badges);

    var observer = new MutationObserver(function () {
      decorate(container, badges);
    });

    observer.observe(container, { childList: true, subtree: true });
  }

  function contains(value, phrase) {
    return String(value || "").toLowerCase().indexOf(phrase) !== -1;
  }

  /**
   * Filter the documentation by tag/method or by action.
   *
   * Swagger UI matches the search text against the tag names only, and here
   * the tags are the HTTP methods (`GET`, `POST`, ...), so the search box
   * cannot find a single action. This plugin replaces `fn.opsFilter`: a tag
   * is kept when its name matches, otherwise only the operations whose action
   * name (`operationId`, falling back to the `/<action_name>` path) matches
   * are kept. Both comparisons ignore the case.
   */
  function actionFilterPlugin() {
    return {
      fn: {
        opsFilter: function (taggedOperations, phrase) {
          var needle = String(phrase || "").trim().toLowerCase();

          if (!needle) {
            return taggedOperations;
          }

          return taggedOperations
            .map(function (tag, tagName) {
              if (contains(tagName, needle)) {
                return tag;
              }

              var operations = tag.get("operations");

              if (!operations || !operations.filter) {
                return null;
              }

              var matched = operations.filter(function (operation) {
                var action =
                  operation.getIn(["operation", "operationId"]) ||
                  operation.get("path");

                return contains(action, needle);
              });

              return matched.size ? tag.set("operations", matched) : null;
            })
            .filter(function (tag) {
              return tag !== null;
            });
        },
      },
    };
  }

  /**
   * Swagger UI labels the search box "Filter by tag" and offers no option to
   * change the label, so the placeholder of the input is updated to describe
   * what the filter matches.
   */
  function updateFilterPlaceholder(container) {
    var input = container.querySelector(".operation-filter-input");

    if (input) {
      input.setAttribute("placeholder", "Filter by method or action");
    }
  }

  function initialize(container) {
    var config = readConfig();
    var options = Object.assign(
      {
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
        layout: "StandaloneLayout",
        plugins: [actionFilterPlugin],
        onComplete: function () {
          updateFilterPlaceholder(container);
        },
      },
      config.ui || {},
      {
        url: config.specUrl || "ckanapi.json",
        dom_id: "#" + container.id,
      }
    );

    window.apidocsSwaggerUI = SwaggerUIBundle(options);
    watchBadges(container, config.badges || {});
    updateFilterPlaceholder(container);
  }

  window.apidocsInitializer = { initialize: initialize };
})(window, document);

