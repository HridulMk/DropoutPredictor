<template>
    <div class="pattern-wrapper" :style="backgroundStyle">
      <div class="content">
        <slot />
      </div>
    </div>
  </template>
  
  <script>
  export default {
    name: "PatternBackground",
    props: {
      pattern: {
        type: String,
        required: false,
        default: "dots"
      },
      color: {
        type: String,
        default: "#e0e0e0"
      },
      size: {
        type: Number,
        default: 20
      },
      image: {
        type: String,
        default: "" // optional image for background tile
      }
    },
    computed: {
      backgroundStyle() {
        // predefined SVG patterns
        const svgPatterns = {
          dots: `url("data:image/svg+xml,
              <svg xmlns='http://www.w3.org/2000/svg' width='${this.size}' height='${this.size}' fill='${this.color}'>
                <circle cx='${this.size/4}' cy='${this.size/4}' r='2'/>
              </svg>")`,
          
          stripes: `url("data:image/svg+xml,
              <svg xmlns='http://www.w3.org/2000/svg' width='${this.size}' height='${this.size}' fill='${this.color}'>
                <rect width='${this.size}' height='4'/>
              </svg>")`,
  
          grid: `url("data:image/svg+xml,
              <svg xmlns='http://www.w3.org/2000/svg' width='${this.size}' height='${this.size}' stroke='${this.color}' stroke-width='1'>
                <rect width='${this.size}' height='${this.size}' fill='none'/>
              </svg>")`,
        };
  
        return {
          backgroundImage: this.image ? `url('${this.image}')` : svgPatterns[this.pattern],
          backgroundSize: `${this.size}px ${this.size}px`,
          backgroundRepeat: "repeat",
        };
      }
    }
  };
  </script>
  
  <style scoped>
  .pattern-wrapper {
    width: 100%;
    min-height: 200px;
    padding: 20px;
  }
  
  .content {
    position: relative;
    z-index: 2;
  }
  </style>
  